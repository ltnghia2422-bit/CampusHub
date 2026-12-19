"""PostgreSQL integration tests for NotificationService.record_outcome (#22, #99, #108)."""

import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from identity_support import account, tokens_for
from sqlalchemy import Engine, delete, insert, select
from sqlalchemy.orm import Session
from support import add_event, add_user, before_start, event_row

from app.core.clock import FixedClock, get_clock
from app.core.database import build_session_factory, get_store
from app.core.store import SQLAlchemyStore, transaction
from app.core.tokens import get_token_service
from app.main import create_app
from app.models.events import Event, EventStatus
from app.models.participation import (
    NoticeKind,
    Notification,
    NotificationMessage,
    Participation,
    ParticipationChange,
)
from app.notifications.service import (
    NoticeData,
    OutcomeKeyConflictError,
    build_notification_service,
)


def _clear_notifications(engine: Engine) -> None:
    with engine.begin() as db:
        db.execute(delete(Notification))
        db.execute(delete(NotificationMessage))


def _clear_participations(engine: Engine) -> None:
    with engine.begin() as db:
        db.execute(delete(ParticipationChange))
        db.execute(delete(Participation))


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
        ("event_update:persist:1:N3", NoticeKind.N3, "Event updated", "Event schedule updated."),
        ("event_cancel:persist", NoticeKind.N4, "Event cancelled", "Organizer cancelled."),
        ("event_reminder:persist:N5", NoticeKind.N5, "Reminder", "Event starts soon."),
        ("organizer_decision:persist:N6", NoticeKind.N6, "Approved", "Organizer request approved."),
        ("event_review:persist:N7", NoticeKind.N7, "Event approved", "Event review completed."),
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
        messages = db.scalars(select(NotificationMessage).order_by(NotificationMessage.id)).all()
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
        messages = db.scalars(select(NotificationMessage).order_by(NotificationMessage.id)).all()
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


def test_record_outcome_concurrent_same_key_same_and_mismatched_payload(engine: Engine) -> None:
    _clear_notifications(engine)
    event_id, user_a, user_b = _seed_users_and_event(engine, "concurrent")
    store = SQLAlchemyStore(build_session_factory(engine))
    service = build_notification_service()

    # 1. Identical payload racing in two threads: both commit, 1 message, 2 unique deliveries.
    same_barrier = threading.Barrier(2)
    same_notice = NoticeData(
        kind=NoticeKind.N1,
        event_id=event_id,
        subject="Confirmed",
        body="Parallel identical payload.",
    )

    def run_same(recipients: set[int]) -> str:
        with transaction(store) as tx:
            same_barrier.wait(timeout=5)
            service.record_outcome(tx, "concurrent:same:N1", recipients, same_notice)
        return "ok"

    with ThreadPoolExecutor(max_workers=2) as pool:
        same_futures = [pool.submit(run_same, {user_a}), pool.submit(run_same, {user_a, user_b})]
        assert [f.result(timeout=10) for f in same_futures] == ["ok", "ok"]

    with Session(engine) as db:
        same_messages = db.scalars(
            select(NotificationMessage).where(
                NotificationMessage.outcome_key == "concurrent:same:N1"
            )
        ).all()
        assert len(same_messages) == 1
        same_deliveries = db.scalars(
            select(Notification.recipient_id)
            .where(Notification.message_id == same_messages[0].id)
            .order_by(Notification.recipient_id)
        ).all()
        assert same_deliveries == sorted([user_a, user_b])

    # 2. Mismatched payload racing in two threads: 1 commits, 1 raises conflict & rolls back.
    mismatch_barrier = threading.Barrier(2)

    def run_mismatch(label: str, recipient: int) -> str:
        try:
            with transaction(store) as tx:
                mismatch_barrier.wait(timeout=5)
                service.record_outcome(
                    tx,
                    f"concurrent:sibling:{label}",
                    {recipient},
                    NoticeData(
                        kind=NoticeKind.N2,
                        event_id=event_id,
                        subject="Sibling",
                        body=f"Sibling {label}",
                    ),
                )
                service.record_outcome(
                    tx,
                    "concurrent:mismatch:N4",
                    {recipient},
                    NoticeData(
                        kind=NoticeKind.N4,
                        event_id=event_id,
                        subject="Cancelled",
                        body=f"Reason {label}",
                    ),
                )
            return f"ok:{label}"
        except OutcomeKeyConflictError:
            return f"conflict:{label}"

    with ThreadPoolExecutor(max_workers=2) as pool:
        mismatch_futures = [
            pool.submit(run_mismatch, "A", user_a),
            pool.submit(run_mismatch, "B", user_b),
        ]
        outcomes = [f.result(timeout=10) for f in mismatch_futures]

    ok_outcomes = [o for o in outcomes if o.startswith("ok:")]
    conflict_outcomes = [o for o in outcomes if o.startswith("conflict:")]
    assert len(ok_outcomes) == 1
    assert len(conflict_outcomes) == 1
    winner = ok_outcomes[0].split(":", 1)[1]

    with Session(engine) as db:
        stored_keys = db.scalars(
            select(NotificationMessage.outcome_key)
            .where(NotificationMessage.outcome_key.like("concurrent:%"))
            .order_by(NotificationMessage.outcome_key)
        ).all()
        assert stored_keys == [
            "concurrent:mismatch:N4",
            "concurrent:same:N1",
            f"concurrent:sibling:{winner}",
        ]


def _bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _published_event(engine: Engine, owner_id: int, *, capacity: int, cutoff_hours: float) -> int:
    with engine.begin() as db:
        statement = (
            insert(Event)
            .values(
                **event_row(
                    owner_id,
                    capacity=capacity,
                    status=EventStatus.PUBLISHED.value,
                    cutoff_at=before_start(cutoff_hours),
                )
            )
            .returning(Event.id)
        )
        return int(db.execute(statement).scalar_one())


def test_registrations_register_and_cancel_write_real_n1_n2_notifications(
    engine: Engine,
) -> None:
    _clear_notifications(engine)
    owner_id = account(engine, organizer_enabled=True)
    student_id = account(engine, student=True)
    event_id = _published_event(engine, owner_id, capacity=5, cutoff_hours=48)

    clock = FixedClock(before_start(96))
    store = SQLAlchemyStore(build_session_factory(engine))
    tokens = tokens_for(clock)
    headers = _bearer(tokens.issue(student_id).token)

    app = create_app()
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_token_service] = lambda: tokens

    with TestClient(app) as client:
        reg = client.post(f"/api/registrations/events/{event_id}", headers=headers)
        assert reg.status_code == 200
        assert reg.json()["status"] == "Registered"

        cancel = client.post(
            f"/api/registrations/events/{event_id}/cancel",
            headers=headers,
            json={"expectedCycle": 1},
        )
        assert cancel.status_code == 200
        assert cancel.json()["status"] == "CancelledByUser"

    with Session(engine) as db:
        rows = db.execute(
            select(
                Notification.recipient_id,
                NotificationMessage.kind,
                NotificationMessage.event_id,
            )
            .join(NotificationMessage, Notification.message_id == NotificationMessage.id)
            .order_by(Notification.id)
        ).all()

    assert rows == [
        (student_id, NoticeKind.N1.value, event_id),
        (student_id, NoticeKind.N2.value, event_id),
    ]


def test_priority_release_endpoint_uses_real_notification_provider(
    engine: Engine,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _clear_notifications(engine)
    _clear_participations(engine)
    owner_id = account(engine, organizer_enabled=True)
    user_first = account(engine, student=False)
    user_second = account(engine, student=False)
    event_id = _published_event(engine, owner_id, capacity=1, cutoff_hours=48)

    clock = FixedClock(before_start(96))
    store = SQLAlchemyStore(build_session_factory(engine))
    tokens = tokens_for(clock)
    secret = uuid4().hex

    monkeypatch.setenv("SCHEDULER_SECRET", secret)

    app = create_app()
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_token_service] = lambda: tokens

    with TestClient(app) as client:
        first_res = client.post(
            f"/api/registrations/events/{event_id}",
            headers=_bearer(tokens.issue(user_first).token),
        )
        assert first_res.status_code == 200
        assert first_res.json()["status"] == "PendingConfirmation"

        clock.set(before_start(96) + timedelta(minutes=1))
        second_res = client.post(
            f"/api/registrations/events/{event_id}",
            headers=_bearer(tokens.issue(user_second).token),
        )
        assert second_res.status_code == 200
        assert second_res.json()["status"] == "PendingConfirmation"

        clock.set(before_start(71))
        release_headers = {"X-Scheduler-Secret": secret}
        first_tick = client.post("/api/internal/registrations/release", headers=release_headers)
        assert first_tick.status_code == 200
        assert first_tick.json() == {"processed": 2}

        second_tick = client.post("/api/internal/registrations/release", headers=release_headers)
        assert second_tick.status_code == 200
        assert second_tick.json() == {"processed": 0}

    with Session(engine) as db:
        rows = db.execute(
            select(
                Notification.recipient_id,
                NotificationMessage.kind,
                NotificationMessage.body,
            )
            .join(NotificationMessage, Notification.message_id == NotificationMessage.id)
            .order_by(Notification.id)
        ).all()

    assert [(r[0], r[1]) for r in rows] == [
        (user_first, NoticeKind.N1.value),
        (user_second, NoticeKind.PENDING_FULL_FAILURE.value),
    ]
    assert rows[1][2] == "Registration unsuccessful — Event full"
