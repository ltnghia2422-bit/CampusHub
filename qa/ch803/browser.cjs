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
    async function post(cancel) {
      const r = await page.evaluate(
        async ({ id, cancel }) => {
          const res = await fetch(
            "/api/registrations/events/" + id + (cancel ? "/cancel" : ""),
            {
              method: "POST",
              headers: {
                Authorization:
                  "Bearer " + localStorage.getItem("campushub.token"),
                "Content-Type": "application/json",
              },
              body: cancel ? JSON.stringify({ expectedCycle: 1 }) : undefined,
            },
          );
          const j = await res.json();
          return [res.status, j];
        },
        { id: QA_EVENT, cancel },
      );
      const [status, j] = r;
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
    if (recovery) {
      expect(first.remaining_seats).toBe(3);
      expect(first.allowed_actions).toEqual(["register"]);
      const cancel = c === "TC32-P2";
      const base = origin + "/api/registrations/events/" + QA_EVENT;
      const target = base + (cancel ? "/cancel" : "");
      if (cancel) {
        expect(await post(false)).toEqual([200, "Registered"]);
        const ready = await details(() => page.reload());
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
      await expect(post(cancel)).rejects.toThrow();
      const state = cancel ? "CancelledByUser" : "Registered";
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
      const d = await details(() => page.reload());
      expect(d.remaining_seats).toBe(c === "pending" ? 1 : 0);
      if (c !== "full")
        expect(d.allowed_actions).toEqual([
          c === "pending" ? "withdraw_pending" : "cancel",
        ]);
    }
    if (c === "withdraw" || c === "cancel") {
      expect(await post(true)).toEqual([200, "CancelledByUser"]);
      const d = await details(() => page.reload());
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
