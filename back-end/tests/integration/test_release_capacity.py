"""TC-71/89: force both PostgreSQL lock orders for revision approval and priority release."""

import time
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from identity_support import account
from sqlalchemy import insert, select, text, update
from support import event_row
from test_admin_reviews import ReviewKind, _seed_review
from test_registration import snapshot

from app.core.clock import get_clock
from app.core.tokens import get_token_service
from app.main import create_app
from app.models import Event, EventReview, Notification, NotificationMessage


@pytest.mark.parametrize("first", ["review", "release"])
@pytest.mark.parametrize("trial", range(3))
def test_TC_71_TC_89_capacity(engine, scheduler_credentials, first, trial):
    secret = scheduler_credentials
    clock = get_clock()
    tokens = get_token_service(clock)
    owner = account(engine, organizer_enabled=True)
    admin = account(engine, admin_enabled=True)
    users = [account(engine, student=False) for _ in range(2)]

    def auth(uid):
        return {"Authorization": "Bearer " + tokens.issue(uid).token}

    now = clock.now()
    with engine.begin() as db:
        event = db.scalar(
            insert(Event)
            .values(
                **event_row(
                    owner,
                    status="Published",
                    capacity=2,
                    starts_at=now + timedelta(days=10),
                    ends_at=now + timedelta(days=11),
                    cutoff_at=now + timedelta(days=7),
                )
            )
            .returning(Event.id)
        )
    app = create_app()
    assert not app.dependency_overrides
    with TestClient(app) as client:
        for uid in users:
            res = client.post(f"/api/registrations/events/{event}", headers=auth(uid))
            assert res.json()["status"] == "PendingConfirmation"
        start = now + timedelta(hours=70)
        end = start + timedelta(hours=2)
        cutoff = now + timedelta(hours=20)
        with engine.begin() as db:
            db.execute(
                update(Event)
                .where(Event.id == event)
                .values(starts_at=start, ends_at=end, cutoff_at=cutoff)
            )
        review = _seed_review(
            engine,
            event,
            kind=ReviewKind.PUBLISHED_REVISION,
            proposed_capacity=1,
            proposed_starts_at=start,
            proposed_ends_at=end,
            proposed_cutoff_at=cutoff,
            submitted_at=now,
        )

        def decide():
            return client.post(
                f"/api/admin/reviews/{review}/decision",
                headers=auth(admin),
                json={"expectedVersion": 1, "approve": True, "note": "Capacity check"},
            )

        def release():
            return client.post(
                "/api/internal/registrations/release", headers={"X-Scheduler-Secret": secret}
            )

        def wait_locked(count):
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                with engine.connect() as db:
                    waits = db.scalar(
                        text("""SELECT count(*) FROM pg_stat_activity
                        WHERE datname=current_database() AND wait_event_type='Lock'
                        AND query ILIKE '%FOR UPDATE%' AND query ILIKE '%events%'""")
                    )
                if waits >= count:
                    return
                time.sleep(0.025)
            raise AssertionError(f"Missing PostgreSQL lock waits: {count}")

        with ThreadPoolExecutor(max_workers=2) as pool:
            # Queue both live requests behind one row lock before allowing either to write.
            with engine.begin() as lock:
                lock.execute(select(Event.id).where(Event.id == event).with_for_update())
                f = pool.submit(decide if first == "review" else release)
                wait_locked(1)
                g = pool.submit(release if first == "review" else decide)
                wait_locked(2)
            a, b = f.result(15), g.result(15)
            decision, batch = (a, b) if first == "review" else (b, a)
        assert batch.status_code == 200 and batch.json()["processed"] == 2
        assert release().json()["processed"] == 0
        smaller = first == "review"
        assert decision.status_code == (200 if smaller else 409)
        if not smaller:
            assert "capacity" in decision.text.lower()
        with engine.connect() as db:
            assert db.execute(
                select(Event.capacity, Event.version).where(Event.id == event)
            ).one() == ((1, 2) if smaller else (2, 1))
            assert db.scalar(select(EventReview.status).where(EventReview.id == review)) == (
                "Approved" if smaller else "PendingReview"
            )
            notices = db.execute(
                select(NotificationMessage.kind, Notification.recipient_id)
                .join(Notification, Notification.message_id == NotificationMessage.id)
                .where(NotificationMessage.event_id == event)
            ).all()
        pairs = snapshot(engine, event)[0]
        assert [x[1] for x in pairs] == ["Registered", "RejectedFull" if smaller else "Registered"]
        expected = [("N1", users[0]), ("PendingFullFailure" if smaller else "N1", users[1])]
        if smaller:
            expected.append(("N5", owner))
        assert sorted(notices) == sorted(expected)
