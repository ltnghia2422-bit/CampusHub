"""TC-26/63/115: exercise both scheduler entry points against the default application."""

import secrets
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from identity_support import account
from sqlalchemy import insert, select, update
from support import event_row
from test_registration import snapshot

from app.core.clock import get_clock
from app.core.tokens import get_token_service
from app.main import create_app
from app.models import Event, Notification, NotificationMessage


@pytest.mark.parametrize("mode", ["P1-missing", "P2-wrong", "P3-valid", "startup"])
def test_TC_26_63_115(engine, scheduler_credentials, mode):
    restart = mode == "startup"
    secret = scheduler_credentials
    clock = get_clock()
    tokens = get_token_service(clock)
    owner = account(engine, organizer_enabled=True)
    student = account(engine, student=True)
    student_headers = {"Authorization": "Bearer " + tokens.issue(student).token}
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

    guests = [account(engine, student=False) for _ in range(2)]
    route = "/api/internal/registrations/release"
    h = {"X-Scheduler-Secret": secret}

    def verify(client, expected):
        if mode in ("P1-missing", "P2-wrong"):
            before = snapshot(engine, event)
            bad = {} if mode == "P1-missing" else {"X-Scheduler-Secret": secrets.token_hex(32)}
            denied = client.post(route, headers=bad)
            assert denied.status_code == 403
            assert "processed" not in denied.text and secret not in denied.text
            assert snapshot(engine, event) == before
            # Drain the verified unchanged queue so the next startup is independent.
        for n in [expected, 0]:
            res = client.post(route, headers=h)
            assert res.status_code == 200 and res.json() == {"processed": n}
        assert sorted(row[1] for row in snapshot(engine, event)[0]) == [
            "Registered",
            "RejectedFull",
        ]
        with engine.connect() as db:
            rows = db.execute(
                select(NotificationMessage.kind, Notification.recipient_id)
                .join(Notification, Notification.message_id == NotificationMessage.id)
                .where(NotificationMessage.event_id == event)
                .order_by(NotificationMessage.id)
            ).all()
            assert rows == [("N1", guests[0]), ("PendingFullFailure", guests[1])]

    app = create_app()
    assert not app.dependency_overrides
    with TestClient(app) as client:
        for user in guests:
            response = client.post(
                f"/api/registrations/events/{event}",
                headers={"Authorization": "Bearer " + tokens.issue(user).token},
            )
            assert response.json()["status"] == "PendingConfirmation"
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
        before = snapshot(engine, event)
        assert len(before[0]) == 2 and all(row[1] == "PendingConfirmation" for row in before[0])
        if not restart:
            late = client.post(f"/api/registrations/events/{event}", headers=student_headers)
            assert late.status_code == 409
            assert snapshot(engine, event) == before
            verify(client, 2)
    if restart:
        with TestClient(create_app()) as client:
            verify(client, 0)
