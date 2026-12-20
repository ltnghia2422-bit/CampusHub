"""PostgreSQL integration tests for F06-EXT Email Notifications (FR-44, FR-44.1 / N11)."""

from datetime import timedelta

from alembic.config import Config
from fastapi.testclient import TestClient
from identity_support import T0, account, change, tokens_for
from sqlalchemy import Engine, delete, insert, inspect, select
from sqlalchemy.orm import Session
from support import before_start, event_row

from alembic import command
from app.core.clock import FixedClock, get_clock
from app.core.database import build_session_factory, get_store
from app.core.store import SQLAlchemyStore
from app.core.tokens import get_token_service
from app.main import create_app
from app.models.events import Event, EventStatus
from app.models.identity import AccountStatus, User
from app.models.participation import (
    NoticeKind,
    Notification,
    NotificationMessage,
    Participation,
    ParticipationChange,
    ParticipationStatus,
)
from app.notifications.email import EmailCopy, EmailSender, get_email_sender


class _NoopReleaseTask:
    def tick(self) -> int:
        return 0


class _SpyEmailSender:
    def __init__(self, *, fail_with: Exception | None = None) -> None:
        self.attempts: list[EmailCopy] = []
        self._fail_with = fail_with

    def send(self, email: EmailCopy) -> None:
        self.attempts.append(email)
        if self._fail_with is not None:
            raise self._fail_with


def _bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _clear_tables(engine: Engine) -> None:
    with engine.begin() as db:
        db.execute(delete(Notification))
        db.execute(delete(NotificationMessage))
        db.execute(delete(ParticipationChange))
        db.execute(delete(Participation))


def _make_client(
    engine: Engine,
    clock: FixedClock,
    email_sender: EmailSender,
) -> tuple[TestClient, SQLAlchemyStore, dict[str, object]]:
    store = SQLAlchemyStore(build_session_factory(engine))
    tokens = tokens_for(clock)
    app = create_app(release_task=_NoopReleaseTask())  # type: ignore[arg-type]
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_token_service] = lambda: tokens
    app.dependency_overrides[get_email_sender] = lambda: email_sender
    return TestClient(app), store, {"tokens": tokens}


def _published_event(engine: Engine, owner_id: int, *, capacity: int = 5) -> int:
    with engine.begin() as db:
        statement = (
            insert(Event)
            .values(
                event_row(
                    owner_id,
                    status=EventStatus.PUBLISHED,
                    starts_at=T0 + timedelta(days=5),
                    ends_at=T0 + timedelta(days=5, hours=2),
                    cutoff_at=before_start(T0 + timedelta(days=5), hours=72),
                    capacity=capacity,
                )
            )
            .returning(Event.id)
        )
        return int(db.execute(statement).scalar_one())


def _email_of(engine: Engine, user_id: int) -> str:
    with Session(engine) as session:
        user = session.get(User, user_id)
        assert user is not None
        return user.email


def test_preferences_api_defaults_toggle_and_auth(engine: Engine) -> None:
    _clear_tables(engine)
    clock = FixedClock(T0)
    sender = _SpyEmailSender()
    client, _, ctx = _make_client(engine, clock, sender)
    tokens = ctx["tokens"]

    user_id = account(engine, student=True)
    disabled_id = account(engine)
    change(engine, disabled_id, status=AccountStatus.DISABLED)

    user_token = tokens.issue(user_id).token  # type: ignore[attr-defined]
    disabled_token = tokens.issue(disabled_id).token  # type: ignore[attr-defined]

    # Unauthenticated and disabled accounts are rejected.
    assert client.get("/api/notifications/preferences").status_code == 401
    assert (
        client.put(
            "/api/notifications/preferences",
            json={"emailNotificationsEnabled": False},
        ).status_code
        == 401
    )
    assert (
        client.get("/api/notifications/preferences", headers=_bearer(disabled_token)).status_code
        == 403
    )

    # Default is enabled (true).
    initial = client.get("/api/notifications/preferences", headers=_bearer(user_token))
    assert initial.status_code == 200
    assert initial.json() == {"emailNotificationsEnabled": True}

    # Toggle off and verify persistence in users table.
    off = client.put(
        "/api/notifications/preferences",
        headers=_bearer(user_token),
        json={"emailNotificationsEnabled": False},
    )
    assert off.status_code == 200
    assert off.json() == {"emailNotificationsEnabled": False}
    with Session(engine) as session:
        user = session.get(User, user_id)
        assert user is not None
        assert user.email_notifications_enabled is False

    # Toggle back on.
    on = client.put(
        "/api/notifications/preferences",
        headers=_bearer(user_token),
        json={"emailNotificationsEnabled": True},
    )
    assert on.status_code == 200
    assert on.json() == {"emailNotificationsEnabled": True}


def test_smtp_timeout_does_not_rollback_participation_or_notification(engine: Engine) -> None:
    """FR-44.1 / BR-11: mock SMTP timeout must leave participations & notifications committed."""
    _clear_tables(engine)
    clock = FixedClock(T0)
    timeout_sender = _SpyEmailSender(fail_with=TimeoutError("SMTP server timed out"))
    client, _, ctx = _make_client(engine, clock, timeout_sender)
    tokens = ctx["tokens"]

    owner_id = account(engine, organizer_enabled=True)
    student_id = account(engine, student=True)
    student_email = _email_of(engine, student_id)
    event_id = _published_event(engine, owner_id, capacity=5)
    student_token = tokens.issue(student_id).token  # type: ignore[attr-defined]

    response = client.post(
        f"/api/registrations/events/{event_id}",
        headers=_bearer(student_token),
    )

    assert response.status_code == 200
    assert response.json()["status"] == ParticipationStatus.REGISTERED.value

    # Email copy was attempted asynchronously via BackgroundTasks despite SMTP timeout.
    assert len(timeout_sender.attempts) == 1
    assert timeout_sender.attempts[0].to_email == student_email
    assert timeout_sender.attempts[0].kind == NoticeKind.N1
    assert timeout_sender.attempts[0].event_id == event_id

    # Both participation and in-app notification committed 100% cleanly.
    with Session(engine) as session:
        part = session.scalar(
            select(Participation).where(
                Participation.event_id == event_id,
                Participation.user_id == student_id,
            )
        )
        assert part is not None
        assert part.status == ParticipationStatus.REGISTERED.value

        inbox_rows = (
            session.execute(
                select(NotificationMessage.kind)
                .join(Notification, Notification.message_id == NotificationMessage.id)
                .where(Notification.recipient_id == student_id)
            )
            .scalars()
            .all()
        )
        assert inbox_rows == [NoticeKind.N1.value]


def test_email_copy_respects_opt_out_idempotency_and_rollback(engine: Engine) -> None:
    _clear_tables(engine)
    clock = FixedClock(T0)
    sender = _SpyEmailSender()
    client, _, ctx = _make_client(engine, clock, sender)
    tokens = ctx["tokens"]

    owner_id = account(engine, organizer_enabled=True)
    opted_in_id = account(engine, student=True)
    opted_out_id = account(engine, student=True)
    opted_in_email = _email_of(engine, opted_in_id)
    opted_out_email = _email_of(engine, opted_out_id)
    event_id = _published_event(engine, owner_id, capacity=5)

    owner_token = tokens.issue(owner_id).token  # type: ignore[attr-defined]
    in_token = tokens.issue(opted_in_id).token  # type: ignore[attr-defined]
    out_token = tokens.issue(opted_out_id).token  # type: ignore[attr-defined]

    # opted_out disables email notifications before registering.
    toggle = client.put(
        "/api/notifications/preferences",
        headers=_bearer(out_token),
        json={"emailNotificationsEnabled": False},
    )
    assert toggle.status_code == 200

    assert (
        client.post(f"/api/registrations/events/{event_id}", headers=_bearer(in_token)).status_code
        == 200
    )
    assert (
        client.post(f"/api/registrations/events/{event_id}", headers=_bearer(out_token)).status_code
        == 200
    )
    # Only opted-in user got an N1 email copy, though both got in-app N1.
    assert [c.to_email for c in sender.attempts] == [opted_in_email]

    # Organizer sends N8 with Idempotency-Key twice -> only opted-in user gets 1 email total.
    sender.attempts.clear()
    first_send = client.post(
        f"/api/notifications/events/{event_id}/send",
        headers={**_bearer(owner_token), "Idempotency-Key": "n8-email-key-1"},
        json={"subject": "Bring laptop", "body": "Lab session starts at 8 AM."},
    )
    replay_send = client.post(
        f"/api/notifications/events/{event_id}/send",
        headers={**_bearer(owner_token), "Idempotency-Key": "n8-email-key-1"},
        json={"subject": "Bring laptop", "body": "Lab session starts at 8 AM."},
    )
    assert first_send.status_code == 200
    assert first_send.json() == {"recipientCount": 2}
    assert replay_send.status_code == 200
    assert [c.to_email for c in sender.attempts] == [opted_in_email]
    assert sender.attempts[0].kind == NoticeKind.N8

    # Conflict (409) rolls back and sends zero emails.
    sender.attempts.clear()
    conflict_send = client.post(
        f"/api/notifications/events/{event_id}/send",
        headers={**_bearer(owner_token), "Idempotency-Key": "n8-email-key-1"},
        json={"subject": "Different subject", "body": "Should fail with 409."},
    )
    assert conflict_send.status_code == 409
    assert sender.attempts == []

    # Admin broadcast (N9) respects opt-out and Idempotency-Key replay.
    admin_id = account(engine, admin_enabled=True)
    admin_token = tokens.issue(admin_id).token  # type: ignore[attr-defined]
    sender.attempts.clear()
    bc_first = client.post(
        "/api/notifications/broadcast",
        headers={**_bearer(admin_token), "Idempotency-Key": "n9-email-key-1"},
        json={"subject": "System notice", "body": "Scheduled maintenance tonight."},
    )
    bc_replay = client.post(
        "/api/notifications/broadcast",
        headers={**_bearer(admin_token), "Idempotency-Key": "n9-email-key-1"},
        json={"subject": "System notice", "body": "Scheduled maintenance tonight."},
    )
    assert bc_first.status_code == 200
    assert bc_replay.status_code == 200
    emailed = {c.to_email for c in sender.attempts}
    assert opted_in_email in emailed
    assert opted_out_email not in emailed
    assert all(c.kind == NoticeKind.N9 and c.event_id is None for c in sender.attempts)


def test_migration_0005_downgrade_and_upgrade(alembic_config: Config, engine: Engine) -> None:
    cols_before = {col["name"] for col in inspect(engine).get_columns("users")}
    assert "email_notifications_enabled" in cols_before

    command.downgrade(alembic_config, "0004_attendance")
    cols_down = {col["name"] for col in inspect(engine).get_columns("users")}
    assert "email_notifications_enabled" not in cols_down

    command.upgrade(alembic_config, "head")
    cols_up = {col["name"] for col in inspect(engine).get_columns("users")}
    assert "email_notifications_enabled" in cols_up
