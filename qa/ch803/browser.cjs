const { chromium, firefox, expect } = require("@playwright/test");
const {
  QA_PORT,
  QA_EVENT,
  QA_CASE: c,
  QA_EMAIL,
  QA_PASSWORD,
  QA_OUT,
  QA_CHANNEL: channel,
  QA_WIDTH,
} = process.env;
const origin = "http://127.0.0.1:" + QA_PORT,
  path = "/events/" + QA_EVENT,
  width = Number(QA_WIDTH);
(async () => {
  const browser = await (channel === "firefox"
    ? firefox.launch()
    : chromium.launch(channel === "chromium" ? {} : { channel }));
  const errors = [],
    log = [];
  try {
    const page = await browser.newPage({
      viewport: { width, height: width === 360 ? 800 : 768 },
    });
    page.setDefaultTimeout(8000);
    page.on("pageerror", (e) => errors.push(e.message));
    async function details(action) {
      const result = page.waitForResponse(
        (r) => r.url() === origin + "/api" + path,
      );
      await action();
      const res = await result;
      expect(res.status()).toBe(200);
      const d = await res.json();
      await expect(page.getByRole("heading", { name: d.title })).toBeVisible();
      await expect(
        page.getByText(
          d.registered_count +
            " of " +
            d.capacity +
            " registered, " +
            d.remaining_seats +
            " left",
        ),
      ).toBeVisible();
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBeTruthy();
      log.push([
        d.remaining_seats,
        d.my_participation?.status,
        d.allowed_actions,
      ]);
      return d;
    }
    await page.goto(origin + "/login?returnTo=" + encodeURIComponent(path));
    await page.fill("#email", QA_EMAIL);
    await page.fill("#password", QA_PASSWORD);
    const first = await details(() =>
      page.locator("button[type=submit]").click(),
    );
    expect(first.allowed_actions).toEqual(
      c === "full" ? [] : [c === "withdraw" ? "withdraw_pending" : "register"],
    );
    if (c === "withdraw")
      expect(Date.parse(first.cutoff_at)).toBeLessThan(Date.now());
    const recovery = c === "TC32-P1" || c === "TC32-P2";
    const panel = page.getByRole("region", { name: "Registration" });
    const base = origin + "/api/registrations/events/" + QA_EVENT;
    const button = (name) => panel.getByRole("button", { name, exact: true });
    const capture = (locator, screen) =>
      locator.screenshot({
        path:
          QA_OUT +
          "/" +
          channel +
          "-" +
          width +
          "-" +
          c +
          "-" +
          screen +
          ".png",
        animations: "disabled",
      });
    const registered = "You are registered.";
    const cancelledText = "You cancelled your registration.";
    const pendingText = "Pending. This request does not hold a seat yet.";
    async function clickAction(cancel) {
      if (!cancel) return button("Register").click();
      const withdraw = c === "withdraw";
      await button(
        withdraw ? "Withdraw request" : "Cancel registration",
      ).click();
      await expect(button("Keep it")).toBeVisible();
      await button(
        withdraw ? "Yes, withdraw request" : "Yes, cancel registration",
      ).click();
    }
    async function post(cancel) {
      let status, j;
      if (c === "full") {
        await expect(
          panel.getByText("No registration actions are available."),
        ).toBeVisible();
        await expect(button("Register")).toHaveCount(0);
        await capture(panel, "full");
        // Keep the independent API refusal check when SCR-04 hides the action.
        [status, j] = await page.evaluate(async (url) => {
          const res = await fetch(url, {
            method: "POST",
            headers: {
              Authorization:
                "Bearer " + localStorage.getItem("campushub.token"),
            },
          });
          return [res.status, await res.json()];
        }, base);
      } else {
        const target = base + (cancel ? "/cancel" : "");
        const [response] = await Promise.all([
          page.waitForResponse(
            (r) => r.url() === target && r.request().method() === "POST",
          ),
          clickAction(cancel),
        ]);
        if (cancel)
          expect(response.request().postDataJSON()).toEqual({
            expectedCycle: 1,
          });
        status = response.status();
        j = await response.json();
        await expect(page).toHaveURL(origin + path + "/result");
        await expect(
          page.getByRole("heading", { name: "Registration result" }),
        ).toBeVisible();
        const label =
          c === "withdraw"
            ? "Your request was withdrawn."
            : cancel
              ? cancelledText
              : c === "pending"
                ? pendingText
                : registered;
        await expect(page.getByRole("status")).toHaveText(label);
        await expect(
          page.getByText("Seats left: " + j.remainingSeats, { exact: true }),
        ).toBeVisible();
        expect(
          await page.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth,
          ),
        ).toBeTruthy();
        await capture(page.getByRole("main"), "result");
        log.push({ screen: "SCR-05", label, seats: j.remainingSeats });
      }
      if (status === 200) {
        expect(j.eventId).toBe(Number(QA_EVENT));
        expect(j.cycleNo).toBe(1);
        expect(Date.parse(j.changedAt)).toBeGreaterThanOrEqual(
          Date.parse(j.requestedAt),
        );
        const expectedSeats = recovery ? 2 : cancel || c === "pending" ? 1 : 0;
        expect(j.remainingSeats).toBe(expectedSeats);
      }
      const outcome = [status, j.status ?? j.error?.code];
      log.push(outcome);
      return outcome;
    }
    const back = () =>
      page.getByRole("link", { name: "Back to the event" }).click();
    if (recovery) {
      expect(first.remaining_seats).toBe(3);
      expect(first.allowed_actions).toEqual(["register"]);
      const cancel = c === "TC32-P2";
      const target = base + (cancel ? "/cancel" : "");
      if (cancel) {
        expect(await post(false)).toEqual([200, "Registered"]);
        const ready = await details(back);
        expect(ready.my_participation.status).toBe("Registered");
        expect(ready.allowed_actions).toEqual(["cancel"]);
      }
      let sends = 0,
        failed = 0,
        server;
      page.on("request", (req) => {
        if (
          req.method() === "POST" &&
          [base, base + "/cancel"].includes(req.url())
        )
          sends++;
      });
      page.on("requestfailed", (req) => {
        if (req.url() === target && req.method() === "POST") failed++;
      });
      await page.route(
        target,
        async (route) => {
          try {
            const res = await route.fetch({ maxRetries: 0 });
            const data = await res.json();
            server = [res.status(), data.status, data.cycleNo];
          } finally {
            await route.abort("failed");
          }
        },
        { times: 1 },
      );
      const refreshed = await details(() => clickAction(cancel));
      const alert = panel.getByRole("alert");
      await expect(alert).toContainText("Connection lost");
      await expect(alert).toContainText("check it before trying again");
      await expect(
        panel.getByText(cancel ? cancelledText : registered, { exact: true }),
      ).toBeVisible();
      await expect(
        button(cancel ? "Register" : "Cancel registration"),
      ).toBeEnabled();
      await expect(page).toHaveURL(origin + path);
      log.push({
        screen: "SCR-04",
        warning: await alert.innerText(),
        refreshed: refreshed.my_participation.status,
      });
      expect(refreshed.my_participation.status).toBe(
        cancel ? "CancelledByUser" : "Registered",
      );
      const state = cancel ? "CancelledByUser" : "Registered";
      await capture(panel, "recovery");
      expect(server).toEqual([200, state, 1]);
      const saved = await details(() => page.reload());
      expect(saved.my_participation.status).toBe(state);
      expect(saved.remaining_seats).toBe(cancel ? 3 : 2);
      expect(saved.allowed_actions).toEqual([cancel ? "register" : "cancel"]);
      expect([sends, failed]).toEqual([1, 1]);
      log.push({ server, sends, failed, state });
    } else if (c !== "withdraw") {
      expect(await post(false)).toEqual(
        c === "full"
          ? [409, "event_full"]
          : [200, c === "pending" ? "PendingConfirmation" : "Registered"],
      );
      const d = await details(c === "full" ? () => page.reload() : back);
      expect(d.remaining_seats).toBe(c === "pending" ? 1 : 0);
      if (c !== "full")
        expect(d.allowed_actions).toEqual([
          c === "pending" ? "withdraw_pending" : "cancel",
        ]);
    }
    if (c === "withdraw" || c === "cancel") {
      expect(await post(true)).toEqual([200, "CancelledByUser"]);
      const d = await details(c === "full" ? () => page.reload() : back);
      expect(d.remaining_seats).toBe(1);
    }
    const cancelled = c === "cancel" || c === "TC32-P2";
    const history = await page.evaluate(async () => {
      const res = await fetch("/api/registrations/me", {
        headers: {
          Authorization: "Bearer " + localStorage.getItem("campushub.token"),
        },
      });
      return [res.status, await res.json()];
    });
    log.push(["history", history[0], history[1].total]);
    if (c === "withdraw" || c === "pending") {
      expect(history[0]).toBe(403);
      expect(history[1].items).toBeUndefined();
    } else {
      const [status, h] = history;
      expect(status).toBe(200);
      expect(h.total).toBe(c === "full" ? 0 : 1);
      expect(h.items.length).toBe(h.total);
      if (h.total) {
        const item = h.items[0];
        expect(item.eventId).toBe(Number(QA_EVENT));
        expect(item.title).toBe("Campus Fair");
        expect(item.status).toBe(cancelled ? "CancelledByUser" : "Registered");
        expect(item.history.map((x) => [x.changeNo, x.toStatus])).toEqual(
          cancelled
            ? [
                [1, "Registered"],
                [2, "CancelledByUser"],
              ]
            : [[1, "Registered"]],
        );
      }
    }
    await page.goto(origin + "/registrations");
    const main = page.getByRole("main");
    if (c === "withdraw" || c === "pending") {
      await expect(main.getByText(/assigned student ID/)).toBeVisible();
      await expect(main.getByRole("article")).toHaveCount(0);
    } else if (c === "full") {
      await expect(main.getByText(/No registrations here/)).toBeVisible();
      await expect(main.getByRole("article")).toHaveCount(0);
    } else {
      const row = main.getByRole("article");
      await expect(row).toHaveCount(1);
      await expect(
        row.getByRole("link", { name: "Campus Fair" }),
      ).toHaveAttribute("href", path);
      await expect(
        row.getByText(cancelled ? "Cancelled by you" : "Registered", {
          exact: true,
        }),
      ).toBeVisible();
      await row.getByText("Registration history").click();
      const changes = row.getByRole("listitem");
      await expect(changes).toHaveCount(cancelled ? 2 : 1);
      await expect(changes.first()).toContainText(/Cycle 1.*Registered/);
      if (cancelled)
        await expect(changes.last()).toContainText(/Cycle 1.*Cancelled by you/);
      await expect(
        row.getByRole("button", { name: "Manage registration" }),
      ).toHaveCount(cancelled ? 0 : 1);
    }
    await expect(
      main.getByRole("heading", { name: "My registrations" }),
    ).toBeVisible();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBeTruthy();
    await capture(main, "SCR-06");
    log.push({
      screen: "SCR-06",
      scenario: c,
      rows: await main.getByRole("article").count(),
    });
    expect(errors).toEqual([]);
  } finally {
    require("fs").writeFileSync(
      QA_OUT + "/" + channel + "-" + width + "-" + c + ".json",
      JSON.stringify({ width, version: browser.version(), log, errors }),
    );
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
