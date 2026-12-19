"""PostgreSQL integration tests for NotificationService.record_outcome (#22, #99, #108)."""

import pytest
from sqlalchemy import Engine, delete, select
from sqlalchemy.orm import Session
from support import add_event, add_user

from app.core.database import build_session_factory
from app.core.store import SQLAlchemyStore, transaction
from app.models.participation import NoticeKind, Notification, NotificationMessage
from app.notifications.service import (
    NoticeData,
    OutcomeKeyConflictError,
    build_notification_service,
)


def _clear_notifications(engine: Engine) -> None:
    with engine.begin() as db:
        db.execute(delete(Notification))
        db.execute(delete(NotificationMessage))


def _seed_users_and_event(engine: Engine, suffix: str) -> tuple[int, int, int]:
    with engine.begin() as db:
        owner = add_user(db, email=f"owner-{suffix}@example.com", organizer_enabled=True)
        user_a = add_user(db, email=f"user-a-{suffix}@example.com")
        user_b = add_user(db, email=f"user-b-{suffix}@example.com")
        event_id = add_event(db, owner)
    return event_id, user_a, user_b


def test_record_outcome_persists_automatic_kinds_and_deduplicates_recipients(
    engine: Engine,
) -> None:
    _clear_notifications(engine)
    event_id, user_a, user_b = _seed_users_and_event(engine, "persist")
    store = SQLAlchemyStore(build_session_factory(engine))
    service = build_notification_service()

    cases = [
        ("participation:1:1:1:N1", NoticeKind.N1, "Confirmed", "Registered for event."),
        ("participation:1:1:2:N2", NoticeKind.N2, "Cancelled", "Cancelled registration."),
        ("event_cancel:persist", NoticeKind.N4, "Event cancelled", "Organizer cancelled."),
        (
            "participation:2:1:2:PendingFullFailure",
            NoticeKind.PENDING_FULL_FAILURE,
            "Registration unsuccessful",
            "Registration unsuccessful — Event full",
        ),
    ]
    with transaction(store) as tx:
        for key, kind, subject, body in cases:
            service.record_outcome(
                tx,
                outcome_key=key,
                recipients=[user_a, user_a, user_b],
                notice=NoticeData(kind=kind, event_id=event_id, subject=subject, body=body),
            )

    with Session(engine) as db:
        messages = db.scalars(
            select(NotificationMessage).order_by(NotificationMessage.id)
        ).all()
        deliveries = db.scalars(select(Notification).order_by(Notification.id)).all()

    assert len(messages) == len(cases)
    assert all(msg.sender_id is None and msg.event_id == event_id for msg in messages)
    assert [msg.kind for msg in messages] == [kind.value for _, kind, _, _ in cases]
    assert len(deliveries) == len(cases) * 2
    assert all(row.read_at is None for row in deliveries)


def test_record_outcome_rolls_back_with_caller_transaction(engine: Engine) -> None:
    _clear_notifications(engine)
    event_id, user_a, _ = _seed_users_and_event(engine, "rollback")
    store = SQLAlchemyStore(build_session_factory(engine))
    service = build_notification_service()

    with pytest.raises(RuntimeError, match="boom"), transaction(store) as tx:
        service.record_outcome(
            tx,
            "participation:rollback:1:1:N1",
            {user_a},
            NoticeData(
                kind=NoticeKind.N1,
                event_id=event_id,
                subject="Confirmed",
                body="Should roll back.",
            ),
        )
        raise RuntimeError("boom")

    with engine.connect() as db:
        assert db.scalars(select(NotificationMessage.id)).all() == []
        assert db.scalars(select(Notification.id)).all() == []


def test_record_outcome_idempotent_retry_keeps_caller_transaction_alive(engine: Engine) -> None:
    _clear_notifications(engine)
    event_id, user_a, user_b = _seed_users_and_event(engine, "retry")
    store = SQLAlchemyStore(build_session_factory(engine))
    service = build_notification_service()
    n1 = NoticeData(
        kind=NoticeKind.N1,
        event_id=event_id,
        subject="Confirmed",
        body="You are registered.",
    )
    n2 = NoticeData(
        kind=NoticeKind.N2,
        event_id=event_id,
        subject="Cancelled",
        body="You cancelled.",
    )

    with transaction(store) as tx:
        service.record_outcome(tx, "participation:retry:1:1:N1", {user_a}, n1)

    with transaction(store) as tx:
        service.record_outcome(tx, "participation:retry:1:1:N1", {user_a, user_b}, n1)
        service.record_outcome(tx, "participation:retry:1:1:2:N2", {user_a}, n2)

    with Session(engine) as db:
        messages = db.scalars(
            select(NotificationMessage).order_by(NotificationMessage.id)
        ).all()
        deliveries = db.scalars(select(Notification).order_by(Notification.id)).all()

    assert [m.outcome_key for m in messages] == [
        "participation:retry:1:1:N1",
        "participation:retry:1:1:2:N2",
    ]
    assert len(deliveries) == 3


def test_record_outcome_mismatch_raises_conflict_and_rolls_back_caller_writes(
    engine: Engine,
) -> None:
    _clear_notifications(engine)
    event_id, user_a, _ = _seed_users_and_event(engine, "mismatch")
    store = SQLAlchemyStore(build_session_factory(engine))
    service = build_notification_service()

    with transaction(store) as tx:
        service.record_outcome(
            tx,
            "event_cancel:mismatch",
            {user_a},
            NoticeData(
                kind=NoticeKind.N4,
                event_id=event_id,
                subject="Event cancelled",
                body="Original reason",
            ),
        )

    with pytest.raises(OutcomeKeyConflictError), transaction(store) as tx:
        service.record_outcome(
            tx,
            "participation:sibling:1:1:N1",
            {user_a},
            NoticeData(
                kind=NoticeKind.N1,
                event_id=event_id,
                subject="Sibling",
                body="Must roll back with conflict.",
            ),
        )
        service.record_outcome(
            tx,
            "event_cancel:mismatch",
            {user_a},
            NoticeData(
                kind=NoticeKind.N4,
                event_id=event_id,
                subject="Event cancelled",
                body="Different reason",
            ),
        )

    with engine.connect() as db:
        keys = db.scalars(select(NotificationMessage.outcome_key)).all()
    assert keys == ["event_cancel:mismatch"]
