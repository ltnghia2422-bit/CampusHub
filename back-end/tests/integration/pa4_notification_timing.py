"""TC-96: run explicitly on an idle test database. See docs/TESTING.md for the P07 protocol."""

import json
import os
from datetime import timedelta
from pathlib import Path
from time import get_clock_info, sleep, time_ns
from time import perf_counter_ns as clock_ns

import pytest
from fastapi.testclient import TestClient
from identity_support import account
from sqlalchemy import insert, select, update
from support import event_row

from app.core.clock import get_clock
from app.core.tokens import get_token_service
from app.main import create_app
from app.models import Event, Notification, NotificationMessage


@pytest.mark.parametrize("mode", ["immediate", "delayed", "cancel", "withdraw"])
@pytest.mark.parametrize("trial", range(1, 6))
def test_TC_96_inbox(engine, scheduler_credentials, tmp_path, mode, trial):
    secret = scheduler_credentials
    clock = get_clock()
    tokens = get_token_service(clock)
    owner = account(engine, organizer_enabled=True)
    uid = account(engine, student=mode in ("immediate", "cancel"))
    h = {"Authorization": "Bearer " + tokens.issue(uid).token}
    now = clock.now()
    with engine.begin() as db:
        event = db.scalar(
            insert(Event)
            .values(
                **event_row(
                    owner,
                    status="Published",
                    capacity=1,
                    starts_at=now + timedelta(days=10),
                    ends_at=now + timedelta(days=11),
                    cutoff_at=now + timedelta(days=7),
                )
            )
            .returning(Event.id)
        )
    root = f"/api/registrations/events/{event}"
    kind = "N1" if mode in ("immediate", "delayed") else "N2"
    app = create_app()
    assert not app.dependency_overrides
    offsets = []

    def calibrate():
        for _ in range(12):
            a = clock_ns()
            wall = time_ns()
            b = clock_ns()
            offsets.extend([wall - a, wall - b])

    with TestClient(app) as client:
        if mode != "immediate":
            res = client.post(root, headers=h)
            assert res.status_code == 200 and res.json()["status"] == (
                "Registered" if mode == "cancel" else "PendingConfirmation"
            )
        if mode == "delayed":
            with engine.begin() as db:
                db.execute(
                    update(Event)
                    .where(Event.id == event)
                    .values(
                        starts_at=now + timedelta(hours=70),
                        ends_at=now + timedelta(hours=76),
                        cutoff_at=now - timedelta(hours=2),
                    )
                )

        def action():
            if mode == "immediate":
                return client.post(root, headers=h)
            if mode == "delayed":
                return client.post(
                    "/api/internal/registrations/release", headers={"X-Scheduler-Secret": secret}
                )
            return client.post(root + "/cancel", headers=h, json={"expectedCycle": 1})

        polls = []

        def poll():
            a = clock_ns()
            response = client.get("/api/notifications", headers={**h, "Cache-Control": "no-cache"})
            b = clock_ns()
            assert response.status_code == 200
            items = [
                i for i in response.json()["items"] if i["kind"] == kind and i["eventId"] == event
            ]
            polls.append([a, b, len(items)])
            assert len(items) <= 1
            return bool(items)

        calibrate()
        assert not poll()
        c0 = clock_ns()
        res = action()
        c1 = clock_ns()
        assert res.status_code == 200
        if mode == "delayed":
            assert res.json()["processed"] == 1
        for _ in range(26):
            sleep(max(0, (polls[-1][0] + 250000000 - clock_ns()) / 1e9))
            if poll():
                break
        assert polls[-1][2] == 1
        calibrate()
        delta = (
            max(offsets)
            - min(offsets)
            + max(1, int(get_clock_info("perf_counter").resolution * 1e9))
        )
        lower = max(0, polls[-2][0] - c1 - delta) / 1e6
        upper = (polls[-1][1] - c0 + delta) / 1e6

        def recipients():
            with engine.connect() as db:
                return (
                    db.execute(
                        select(Notification.recipient_id)
                        .join(
                            NotificationMessage, Notification.message_id == NotificationMessage.id
                        )
                        .where(
                            NotificationMessage.event_id == event, NotificationMessage.kind == kind
                        )
                    )
                    .scalars()
                    .all()
                )

        assert recipients() == [uid]
        info = dict(
            mode=mode,
            trial=trial,
            kind=kind,
            event=event,
            recipient=uid,
            cycle=1,
            commit_ns=[c0, c1],
            polls_ns=polls,
            delta_ms=delta / 1e6,
            L_ms=lower,
            U_ms=upper,
        )
        inconclusive = delta > 100000000 or lower <= 5000 < upper
        info["verdict"] = "Inconclusive" if inconclusive else "Fail" if lower > 5000 else "Pass"
        out = Path(os.environ.get("PA4_REPORT_DIR", str(tmp_path)))
        out.mkdir(parents=True, exist_ok=True)
        (out / f"p07-{mode}-{trial}.json").write_text(json.dumps(info), encoding="utf-8")
        if inconclusive:
            pytest.fail("Inconclusive P07 bound. Repeat this variant on a fresh fixture.")
        assert lower <= 5000
        replay = action()
        assert replay.status_code == 200
        if mode == "delayed":
            assert replay.json()["processed"] == 0
        assert recipients() == [uid]
