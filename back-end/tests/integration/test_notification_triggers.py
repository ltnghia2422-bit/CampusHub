"""PA4 pp. 128-129: TC-38 P1-P7, FR-38, AC-F06-1/6. Independent synthetic events."""

from datetime import datetime, timedelta
from typing import Any

import pytest
import test_admin_reviews as r
from fastapi.testclient import TestClient
from sqlalchemy import Engine, select
from sqlalchemy.orm import Session
from test_registration import seed_pair

from app.core.clock import FixedClock, get_clock
from app.core.tokens import get_token_service
from app.main import create_app
from app.models.participation import (
    Follow,
    Notification,
    NotificationMessage,
    Participation,
)


@pytest.mark.parametrize("row", range(1, 8), ids=lambda n: f"P{n}")
def test_TC_38_exact_notice_recipients(
    engine: Engine, scheduler_credentials: str, row: int
) -> None:
    """Exercise each trigger over HTTP and compare committed receipts with every active inbox."""
    now = datetime.fromisoformat("2030-01-10T09:00:00+07:00")
    clock = FixedClock(now)
    app = create_app()
    app.dependency_overrides[get_clock] = lambda: clock
    accounts = dict(
        owner=r.account(engine, organizer_enabled=True),
        admin=r.account(engine, admin_enabled=True),
        student=r.account(engine, student=True),
        peer=r.account(engine, student=True),
        pending=r.account(engine),
        withdrawn=r.account(engine),
        rejected=r.account(engine),
        outsider=r.account(engine, student=True),
        disabled=r.account(engine, student=True, status="Disabled"),
    )
    names = {v: k for k, v in accounts.items()}
    headers = {
        k: r._bearer(get_token_service(clock).issue(v).token)
        for k, v in accounts.items()
        if k != "disabled"
    }
    owner = accounts["owner"]
    initial = row in (5, 6, 7)
    times = dict(
        starts_at=now + timedelta(days=10),
        ends_at=now + timedelta(days=11),
        cutoff_at=now + timedelta(days=7),
    )
    tag = r._seed_tag(engine, f"QA{row}")
    eid = r._seed_event(
        engine,
        owner,
        status=r.EventStatus.PENDING_APPROVAL if initial else r.EventStatus.PUBLISHED,
        capacity=5,
        tag_ids=[tag],
        **times,
    )
    path = f"/api/registrations/events/{eid}"
    with TestClient(app) as client:

        def post(url: str, actor: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
            res = client.post(url, headers=headers[actor], json=payload)
            assert res.status_code == 200, (res.status_code, url)
            data = res.json()
            assert isinstance(data, dict)
            return data

        def inbox(actor: str) -> dict[int, tuple[str, int]]:
            resp = client.get("/api/notifications", headers=headers[actor])
            assert resp.status_code == 200
            data = resp.json()
            assert data["total"] == len(data["items"])
            return {x["id"]: (x["kind"], x["eventId"]) for x in data["items"]}

        def snapshot() -> dict[int, tuple[str, str, int]]:
            with engine.connect() as db:
                return {
                    i: (names.get(uid, "unexpected"), kind, event)
                    for i, uid, kind, event in db.execute(
                        select(
                            Notification.id,
                            Notification.recipient_id,
                            NotificationMessage.kind,
                            NotificationMessage.event_id,
                        ).join(NotificationMessage)
                    )
                }

        if row == 4:
            with Session(engine) as session, session.begin():
                seed_pair(
                    session, accounts["rejected"], eid, ["PendingConfirmation", "RejectedFull"]
                )
            assert post(path, "withdrawn")["status"] == "PendingConfirmation"
            assert (
                post(path + "/cancel", "withdrawn", {"expectedCycle": 1})["status"]
                == "CancelledByUser"
            )
        if row in (2, 3, 4):
            assert post(path, "student")["status"] == "Registered"
        if row in (3, 4):
            assert post(path, "peer")["status"] == "Registered"
            assert post(path, "pending")["status"] == "PendingConfirmation"
        if row == 7:
            for k in ("student", "peer", "pending", "disabled"):
                r._seed_follow(engine, accounts[k], owner)
        if initial or row == 3:
            rid = r._seed_review(
                engine,
                eid,
                kind=r.ReviewKind.INITIAL_SUBMISSION
                if initial
                else r.ReviewKind.PUBLISHED_REVISION,
                proposed_capacity=5,
                proposed_location="Room B",
                tag_ids=[tag],
                submitted_at=now - timedelta(minutes=5),
                **{"proposed_" + k: v for k, v in times.items()},
            )
        with engine.connect() as db:
            pairs = {
                names[uid]: status
                for uid, status in db.execute(
                    select(Participation.user_id, Participation.status).where(
                        Participation.event_id == eid
                    )
                )
            }
            followers = sorted(
                names[uid]
                for uid in db.scalars(
                    select(Follow.follower_id).where(Follow.organizer_id == owner)
                )
            )
            assert db.scalar(select(r.Event.owner_id).where(r.Event.id == eid)) == owner
        expected_pairs = {}
        if row in (2, 3, 4):
            expected_pairs["student"] = "Registered"
        if row in (3, 4):
            expected_pairs.update(peer="Registered", pending="PendingConfirmation")
        if row == 4:
            expected_pairs.update(withdrawn="CancelledByUser", rejected="RejectedFull")
        assert pairs == expected_pairs
        assert followers == (["disabled", "peer", "pending", "student"] if row == 7 else [])
        before = snapshot()
        old = {k: inbox(k) for k in headers}
        if row == 1:
            assert post(path, "student")["status"] == "Registered"
            expected = [("student", "N1")]
        elif row == 2:
            assert (
                post(path + "/cancel", "student", {"expectedCycle": 1})["status"]
                == "CancelledByUser"
            )
            expected = [("student", "N2")]
        elif row == 4:
            assert (
                post(f"/api/organizer/events/{eid}/cancel", "owner", {"reason": "Rain"})["status"]
                == "Cancelled"
            )
            expected = [(k, "N4") for k in ("student", "peer", "pending")]
        else:
            post(
                f"/api/admin/reviews/{rid}/decision",
                "admin",
                {"expectedVersion": 1, "approve": row != 6, "note": "Reviewed"},
            )
            # Approval also notifies the owner, independently of N3 and N7.
            expected = [("owner", "N6" if row == 6 else "N5")]
            if row in (3, 7):
                expected.extend((k, "N3" if row == 3 else "N7") for k in ("student", "peer"))
        after = snapshot()
        assert before.items() <= after.items()
        delta = {i: after[i] for i in after.keys() - before.keys()}
        assert sorted(delta.values()) == sorted((k, kind, eid) for k, kind in expected)
        for k in headers:
            assert inbox(k) == {
                **old[k],
                **{i: (kind, event) for i, (who, kind, event) in delta.items() if k == who},
            }
