"""PostgreSQL integration tests for F06 Notifications & Following APIs (#23-#26)."""

from datetime import timedelta

from fastapi.testclient import TestClient
from identity_support import T0, account, change, tokens_for
from sqlalchemy import Engine, delete, insert, select
from sqlalchemy.orm import Session
from support import before_start, event_row

from app.core.clock import FixedClock, get_clock
from app.core.database import build_session_factory, get_store
from app.core.store import SQLAlchemyStore, transaction
from app.core.tokens import get_token_service
from app.main import create_app
from app.models.events import Event, EventStatus
from app.models.participation import (
    Follow,
    NoticeKind,
    Notification,
    NotificationMessage,
    Participation,
)
from app.notifications.service import NoticeData, build_notification_service


class _NoopReleaseTask:
    def tick(self) -> int:
        return 0


def _bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _clear_tables(engine: Engine) -> None:
    with engine.begin() as db:
        db.execute(delete(Notification))
        db.execute(delete(NotificationMessage))
        db.execute(delete(Follow))
        db.execute(delete(Participation))


def _make_client(
    engine: Engine, clock: FixedClock
) -> tuple[TestClient, SQLAlchemyStore, dict[str, object]]:
    store = SQLAlchemyStore(build_session_factory(engine))
    tokens = tokens_for(clock)
    app = create_app(release_task=_NoopReleaseTask())  # type: ignore[arg-type]
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_token_service] = lambda: tokens
    return TestClient(app), store, {"tokens": tokens}


def _published_event(engine: Engine, owner_id: int) -> int:
    with engine.begin() as db:
        statement = (
            insert(Event)
            .values(
                **event_row(
                    owner_id,
                    status=EventStatus.PUBLISHED.value,
                    cutoff_at=before_start(48),
                )
            )
            .returning(Event.id)
        )
        return int(db.execute(statement).scalar_one())


def _seed_automatic_notice(
    store: SQLAlchemyStore,
    *,
    key: str,
    event_id: int,
    recipients: set[int],
    kind: NoticeKind = NoticeKind.N1,
    subject: str = "Notice",
    body: str = "Body",
) -> None:
    service = build_notification_service()
    with transaction(store) as tx:
        service.record_outcome(
            tx,
            outcome_key=key,
            recipients=recipients,
            notice=NoticeData(kind=kind, event_id=event_id, subject=subject, body=body),
        )


def test_inbox_returns_only_own_newest_first_with_unread_count_and_pagination(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    owner_id = account(engine, organizer_enabled=True)
    user_a = account(engine, student=True)
    user_b = account(engine, student=True)
    event_id = _published_event(engine, owner_id)

    clock = FixedClock(T0)
    client, store, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    headers_a = _bearer(tokens.issue(user_a).token)  # type: ignore[attr-defined]
    headers_b = _bearer(tokens.issue(user_b).token)  # type: ignore[attr-defined]

    for idx in range(1, 4):
        _seed_automatic_notice(
            store,
            key=f"inbox:a:{idx}",
            event_id=event_id,
            recipients={user_a},
            subject=f"Notice {idx}",
            body=f"Body {idx}",
        )
    _seed_automatic_notice(
        store,
        key="inbox:b:1",
        event_id=event_id,
        recipients={user_b},
        subject="Private B",
        body="Only for B",
    )

    with client:
        assert client.get("/api/notifications").status_code == 401

        page1 = client.get("/api/notifications?page=1&pageSize=2", headers=headers_a)
        assert page1.status_code == 200
        data1 = page1.json()
        assert data1["unreadCount"] == 3
        assert data1["total"] == 3
        assert data1["page"] == 1
        assert data1["pageSize"] == 2
        assert [item["subject"] for item in data1["items"]] == ["Notice 3", "Notice 2"]
        assert all(item["isRead"] is False and item["readAt"] is None for item in data1["items"])
        assert all(item["createdAt"].endswith("+07:00") for item in data1["items"])

        page2 = client.get("/api/notifications?page=2&pageSize=2", headers=headers_a)
        assert page2.status_code == 200
        assert [item["subject"] for item in page2.json()["items"]] == ["Notice 1"]

        inbox_b = client.get("/api/notifications", headers=headers_b)
        assert inbox_b.status_code == 200
        assert [item["subject"] for item in inbox_b.json()["items"]] == ["Private B"]

        change(engine, user_a, status="Disabled")
        assert client.get("/api/notifications", headers=headers_a).status_code == 403


def test_mark_read_updates_once_and_hides_other_users_notifications(engine: Engine) -> None:
    _clear_tables(engine)
    owner_id = account(engine, organizer_enabled=True)
    user_a = account(engine, student=True)
    user_b = account(engine, student=True)
    event_id = _published_event(engine, owner_id)

    clock = FixedClock(T0)
    client, store, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    headers_a = _bearer(tokens.issue(user_a).token)  # type: ignore[attr-defined]
    headers_b = _bearer(tokens.issue(user_b).token)  # type: ignore[attr-defined]

    _seed_automatic_notice(
        store, key="read:a:1", event_id=event_id, recipients={user_a}, subject="Read me"
    )
    with Session(engine) as db:
        notif_id = db.scalar(select(Notification.id).where(Notification.recipient_id == user_a))
    assert notif_id is not None

    with client:
        # User B cannot read or probe User A's notification (NFR-10 -> 404).
        denied = client.post(f"/api/notifications/{notif_id}/read", headers=headers_b)
        assert denied.status_code == 404

        first = client.post(f"/api/notifications/{notif_id}/read", headers=headers_a)
        assert first.status_code == 200
        first_body = first.json()
        assert first_body["isRead"] is True
        assert first_body["readAt"] is not None

        # Advancing clock and calling mark_read again preserves original readAt.
        clock.set(T0 + timedelta(minutes=10))
        second = client.post(f"/api/notifications/{notif_id}/read", headers=headers_a)
        assert second.status_code == 200
        assert second.json()["readAt"] == first_body["readAt"]

        inbox_a = client.get("/api/notifications", headers=headers_a).json()
        assert inbox_a["unreadCount"] == 0


def test_mark_all_read_updates_unread_only_and_is_idempotent(engine: Engine) -> None:
    _clear_tables(engine)
    owner_id = account(engine, organizer_enabled=True)
    user_a = account(engine, student=True)
    event_id = _published_event(engine, owner_id)

    clock = FixedClock(T0)
    client, store, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    headers_a = _bearer(tokens.issue(user_a).token)  # type: ignore[attr-defined]

    for idx in range(1, 4):
        _seed_automatic_notice(store, key=f"all:{idx}", event_id=event_id, recipients={user_a})

    with client:
        first_id = client.get("/api/notifications", headers=headers_a).json()["items"][0]["id"]
        first_read = client.post(f"/api/notifications/{first_id}/read", headers=headers_a).json()

        clock.set(T0 + timedelta(minutes=5))
        marked = client.post("/api/notifications/read-all", headers=headers_a)
        assert marked.status_code == 200
        assert marked.json() == {"updatedCount": 2}

        repeat = client.post("/api/notifications/read-all", headers=headers_a)
        assert repeat.status_code == 200
        assert repeat.json() == {"updatedCount": 0}

        items = client.get("/api/notifications", headers=headers_a).json()["items"]
        assert all(item["isRead"] is True for item in items)
        by_id = {item["id"]: item for item in items}
        assert by_id[first_id]["readAt"] == first_read["readAt"]
