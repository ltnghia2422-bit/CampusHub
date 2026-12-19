"""PostgreSQL integration tests for F06 Notifications & Following APIs (#23-#26)."""

from datetime import timedelta

from fastapi.testclient import TestClient
from identity_support import T0, account, change, tokens_for
from sqlalchemy import Engine, delete, insert, select
from sqlalchemy.orm import Session
from support import before_start, event_row

from app.core.clock import APP_TIMEZONE, FixedClock, get_clock
from app.core.database import build_session_factory, get_store
from app.core.store import SQLAlchemyStore, transaction
from app.core.tokens import get_token_service
from app.main import create_app
from app.models.events import Event, EventStatus
from app.models.identity import AccountStatus, User
from app.models.participation import (
    Follow,
    NoticeKind,
    Notification,
    NotificationMessage,
    Participation,
    ParticipationStatus,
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
    empty_user = account(engine, student=True)
    event_id = _published_event(engine, owner_id)

    clock = FixedClock(T0)
    client, store, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    headers_a = _bearer(tokens.issue(user_a).token)  # type: ignore[attr-defined]
    headers_b = _bearer(tokens.issue(user_b).token)  # type: ignore[attr-defined]
    headers_empty = _bearer(tokens.issue(empty_user).token)  # type: ignore[attr-defined]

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

        empty_res = client.get("/api/notifications", headers=headers_empty)
        assert empty_res.status_code == 200
        assert empty_res.json() == {
            "items": [],
            "unreadCount": 0,
            "total": 0,
            "page": 1,
            "pageSize": 20,
        }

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

        before_a = client.get("/api/notifications", headers=headers_a).json()
        assert before_a["unreadCount"] == 1
        assert before_a["items"][0]["isRead"] is False
        assert before_a["items"][0]["readAt"] is None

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
    user_b = account(engine, student=True)
    event_id = _published_event(engine, owner_id)

    clock = FixedClock(T0)
    client, store, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    headers_a = _bearer(tokens.issue(user_a).token)  # type: ignore[attr-defined]
    headers_b = _bearer(tokens.issue(user_b).token)  # type: ignore[attr-defined]

    for idx in range(1, 4):
        _seed_automatic_notice(store, key=f"all:{idx}", event_id=event_id, recipients={user_a})
    _seed_automatic_notice(store, key="all:b:1", event_id=event_id, recipients={user_b})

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

        # Another user's unread notifications are untouched by User A's read-all (TC-41).
        inbox_b = client.get("/api/notifications", headers=headers_b).json()
        assert inbox_b["unreadCount"] == 1
        assert inbox_b["items"][0]["isRead"] is False


def _seed_participation(
    engine: Engine,
    *,
    user_id: int,
    event_id: int,
    status: ParticipationStatus,
) -> None:
    with engine.begin() as db:
        db.execute(
            insert(Participation).values(
                user_id=user_id,
                event_id=event_id,
                cycle_no=1,
                status=status.value,
                requested_at=T0,
                changed_at=T0,
            )
        )


def test_send_n8_delivers_only_to_registered_participants_and_checks_owner(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    owner_id = account(engine, organizer_enabled=True)
    reg_student = account(engine, student=True)
    reg_non_student = account(engine, student=False)
    pending_user = account(engine, student=False)
    cancelled_user = account(engine, student=True)
    rejected_user = account(engine, student=False)
    cancelled_by_org_user = account(engine, student=True)
    event_id = _published_event(engine, owner_id)

    _seed_participation(
        engine, user_id=reg_student, event_id=event_id, status=ParticipationStatus.REGISTERED
    )
    _seed_participation(
        engine, user_id=reg_non_student, event_id=event_id, status=ParticipationStatus.REGISTERED
    )
    _seed_participation(
        engine,
        user_id=pending_user,
        event_id=event_id,
        status=ParticipationStatus.PENDING_CONFIRMATION,
    )
    _seed_participation(
        engine,
        user_id=cancelled_user,
        event_id=event_id,
        status=ParticipationStatus.CANCELLED_BY_USER,
    )
    _seed_participation(
        engine,
        user_id=rejected_user,
        event_id=event_id,
        status=ParticipationStatus.REJECTED_FULL,
    )
    _seed_participation(
        engine,
        user_id=cancelled_by_org_user,
        event_id=event_id,
        status=ParticipationStatus.CANCELLED_BY_ORGANIZER,
    )

    clock = FixedClock(T0)
    client, _, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    owner_headers = _bearer(tokens.issue(owner_id).token)  # type: ignore[attr-defined]

    with client:
        res = client.post(
            f"/api/notifications/events/{event_id}/send",
            headers=owner_headers,
            json={"subject": "  Room changed  ", "body": "  Moved to Hall B.  "},
        )
        assert res.status_code == 200
        assert res.json() == {"recipientCount": 2}

        expected_created = T0.astimezone(APP_TIMEZONE).isoformat()
        for uid in (reg_student, reg_non_student):
            user_headers = _bearer(tokens.issue(uid).token)  # type: ignore[attr-defined]
            inbox = client.get("/api/notifications", headers=user_headers).json()
            assert len(inbox["items"]) == 1
            item = inbox["items"][0]
            assert item["kind"] == "N8"
            assert item["eventId"] == event_id
            assert item["subject"] == "Room changed"
            assert item["body"] == "Moved to Hall B."
            assert item["createdAt"] == expected_created

        # Marking read later produces readAt > createdAt deterministically via Clock.
        clock.set(T0 + timedelta(minutes=5))
        reg_headers = _bearer(tokens.issue(reg_student).token)  # type: ignore[attr-defined]
        notif_id = client.get("/api/notifications", headers=reg_headers).json()["items"][0]["id"]
        read_item = client.post(f"/api/notifications/{notif_id}/read", headers=reg_headers).json()
        assert read_item["readAt"] > read_item["createdAt"]

        for uid in (
            owner_id,
            pending_user,
            cancelled_user,
            rejected_user,
            cancelled_by_org_user,
        ):
            inbox = client.get(
                "/api/notifications",
                headers=_bearer(tokens.issue(uid).token),  # type: ignore[attr-defined]
            ).json()
            assert inbox["items"] == []

    with Session(engine) as db:
        msg = db.scalar(select(NotificationMessage).where(NotificationMessage.kind == "N8"))
        assert msg is not None
        assert msg.sender_id == owner_id
        assert msg.event_id == event_id
        assert msg.created_at == T0


def test_send_n8_rejects_empty_recipients_non_owner_revoked_organizer_and_invalid_body(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    owner_id = account(engine, organizer_enabled=True)
    other_org = account(engine, organizer_enabled=True)
    student = account(engine, student=True)
    event_id = _published_event(engine, owner_id)

    clock = FixedClock(T0)
    client, _, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    owner_headers = _bearer(tokens.issue(owner_id).token)  # type: ignore[attr-defined]
    other_headers = _bearer(tokens.issue(other_org).token)  # type: ignore[attr-defined]
    student_headers = _bearer(tokens.issue(student).token)  # type: ignore[attr-defined]
    payload = {"subject": "Hello", "body": "Details"}

    with client:
        assert (
            client.post(f"/api/notifications/events/{event_id}/send", json=payload).status_code
            == 401
        )
        assert (
            client.post(
                "/api/notifications/events/999999/send", headers=owner_headers, json=payload
            ).status_code
            == 404
        )
        assert (
            client.post(
                f"/api/notifications/events/{event_id}/send", headers=other_headers, json=payload
            ).status_code
            == 403
        )
        assert (
            client.post(
                f"/api/notifications/events/{event_id}/send", headers=student_headers, json=payload
            ).status_code
            == 403
        )
        # 0 Registered participants -> 409 Conflict
        empty_res = client.post(
            f"/api/notifications/events/{event_id}/send", headers=owner_headers, json=payload
        )
        assert empty_res.status_code == 409
        assert empty_res.json()["error"]["code"] == "no_recipients"

        # Invalid subject/body -> 422
        assert (
            client.post(
                f"/api/notifications/events/{event_id}/send",
                headers=owner_headers,
                json={"subject": "   ", "body": "ok"},
            ).status_code
            == 422
        )
        assert (
            client.post(
                f"/api/notifications/events/{event_id}/send",
                headers=owner_headers,
                json={"subject": "a" * 121, "body": "ok"},
            ).status_code
            == 422
        )

        # Revoked organizer cannot send even to their own event
        _seed_participation(
            engine, user_id=student, event_id=event_id, status=ParticipationStatus.REGISTERED
        )
        change(engine, owner_id, organizer_enabled=False)
        assert (
            client.post(
                f"/api/notifications/events/{event_id}/send", headers=owner_headers, json=payload
            ).status_code
            == 403
        )


def test_broadcast_n9_delivers_to_all_active_users_only_and_requires_admin(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    admin_id = account(engine, admin_enabled=True)
    active_1 = account(engine, student=True)
    active_2 = account(engine, organizer_enabled=True)
    dual_role = account(engine, student=True, organizer_enabled=True)
    disabled_user = account(engine, student=True, status="Disabled")

    with Session(engine) as db:
        expected_active_ids = set(
            db.scalars(select(User.id).where(User.status == AccountStatus.ACTIVE.value)).all()
        )
    assert {admin_id, active_1, active_2, dual_role}.issubset(expected_active_ids)
    assert disabled_user not in expected_active_ids

    clock = FixedClock(T0)
    client, _, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    admin_headers = _bearer(tokens.issue(admin_id).token)  # type: ignore[attr-defined]
    student_headers = _bearer(tokens.issue(active_1).token)  # type: ignore[attr-defined]
    org_headers = _bearer(tokens.issue(active_2).token)  # type: ignore[attr-defined]
    payload = {"subject": "Maintenance", "body": "Scheduled tonight."}

    with client:
        assert client.post("/api/notifications/broadcast", json=payload).status_code == 401
        assert (
            client.post(
                "/api/notifications/broadcast", headers=student_headers, json=payload
            ).status_code
            == 403
        )
        assert (
            client.post(
                "/api/notifications/broadcast", headers=org_headers, json=payload
            ).status_code
            == 403
        )

        res = client.post("/api/notifications/broadcast", headers=admin_headers, json=payload)
        assert res.status_code == 200
        # Every Active user receives exactly 1 N9 delivery (dual-role deduplicated); Disabled 0.
        count = res.json()["recipientCount"]
        assert count == len(expected_active_ids)

        with Session(engine) as db:
            msg = db.scalar(select(NotificationMessage).where(NotificationMessage.kind == "N9"))
            assert msg is not None
            assert msg.event_id is None
            assert msg.sender_id == admin_id
            assert msg.created_at == T0
            deliveries = list(
                db.scalars(
                    select(Notification.recipient_id).where(Notification.message_id == msg.id)
                ).all()
            )
        assert len(deliveries) == count
        assert set(deliveries) == expected_active_ids
        assert disabled_user not in deliveries

        change(engine, admin_id, status="Disabled")
        assert (
            client.post(
                "/api/notifications/broadcast", headers=admin_headers, json=payload
            ).status_code
            == 403
        )


def test_follow_and_unfollow_idempotent_for_student_and_creates_no_notifications(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    organizer_id = account(engine, organizer_enabled=True, full_name="Tech Club")
    student_id = account(engine, student=True)
    organizer_student_id = account(engine, student=True, organizer_enabled=True)

    clock = FixedClock(T0)
    client, _, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    student_headers = _bearer(tokens.issue(student_id).token)  # type: ignore[attr-defined]
    org_student_headers = _bearer(tokens.issue(organizer_student_id).token)  # type: ignore[attr-defined]

    with client:
        for _ in range(2):
            res = client.put(
                f"/api/notifications/organizers/{organizer_id}/follow",
                headers=student_headers,
                json={"following": True},
            )
            assert res.status_code == 200
            assert res.json() == {"organizerId": organizer_id, "following": True}

        # An Organizer who also holds a verified MSSV retains student follow capabilities (TC-08).
        org_follow = client.put(
            f"/api/notifications/organizers/{organizer_id}/follow",
            headers=org_student_headers,
            json={"following": True},
        )
        assert org_follow.status_code == 200
        assert (
            len(
                client.get("/api/notifications/following", headers=org_student_headers).json()[
                    "items"
                ]
            )
            == 1
        )

        listing = client.get("/api/notifications/following", headers=student_headers)
        assert listing.status_code == 200
        items = listing.json()["items"]
        assert len(items) == 1
        assert items[0]["organizerId"] == organizer_id
        assert items[0]["fullName"] == "Tech Club"
        assert items[0]["followedAt"].endswith("+07:00")

        with Session(engine) as db:
            assert len(db.scalars(select(Follow.follower_id)).all()) == 2
            assert db.scalars(select(Notification.id)).all() == []

        for _ in range(2):
            unfollow = client.put(
                f"/api/notifications/organizers/{organizer_id}/follow",
                headers=student_headers,
                json={"following": False},
            )
            assert unfollow.status_code == 200
            assert unfollow.json() == {"organizerId": organizer_id, "following": False}

        assert client.get("/api/notifications/following", headers=student_headers).json() == {
            "items": []
        }

        # Unfollowing still succeeds even if the target organizer was later disabled/revoked.
        change(engine, organizer_id, status="Disabled", organizer_enabled=False)
        unfollow_disabled = client.put(
            f"/api/notifications/organizers/{organizer_id}/follow",
            headers=org_student_headers,
            json={"following": False},
        )
        assert unfollow_disabled.status_code == 200
        assert client.get("/api/notifications/following", headers=org_student_headers).json() == {
            "items": []
        }


def test_follow_rejects_non_student_and_ineligible_targets(engine: Engine) -> None:
    _clear_tables(engine)
    organizer_id = account(engine, organizer_enabled=True)
    disabled_org = account(engine, organizer_enabled=True, status="Disabled")
    non_org = account(engine, student=True, organizer_enabled=False)
    regular_user = account(engine, student=False)
    student_id = account(engine, student=True)

    clock = FixedClock(T0)
    client, _, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    regular_headers = _bearer(tokens.issue(regular_user).token)  # type: ignore[attr-defined]
    student_headers = _bearer(tokens.issue(student_id).token)  # type: ignore[attr-defined]

    with client:
        assert (
            client.put(
                f"/api/notifications/organizers/{organizer_id}/follow",
                json={"following": True},
            ).status_code
            == 401
        )
        # User without MSSV -> 403 on follow & listing
        assert (
            client.put(
                f"/api/notifications/organizers/{organizer_id}/follow",
                headers=regular_headers,
                json={"following": True},
            ).status_code
            == 403
        )
        assert (
            client.get("/api/notifications/following", headers=regular_headers).status_code == 403
        )

        # Unknown organizer -> 404
        assert (
            client.put(
                "/api/notifications/organizers/999999/follow",
                headers=student_headers,
                json={"following": True},
            ).status_code
            == 404
        )
        # Non-organizer or Disabled organizer -> 409
        for target_id in (non_org, disabled_org):
            res = client.put(
                f"/api/notifications/organizers/{target_id}/follow",
                headers=student_headers,
                json={"following": True},
            )
            assert res.status_code == 409
            assert res.json()["error"]["code"] == "organizer_unavailable"

        # Disabled student -> 403
        change(engine, student_id, status="Disabled")
        assert (
            client.put(
                f"/api/notifications/organizers/{organizer_id}/follow",
                headers=student_headers,
                json={"following": True},
            ).status_code
            == 403
        )


def test_eligible_follower_ids_filters_active_students_with_mssv(engine: Engine) -> None:
    _clear_tables(engine)
    organizer_id = account(engine, organizer_enabled=True)
    eligible = account(engine, student=True)
    lost_mssv = account(engine, student=True)
    disabled = account(engine, student=True)

    clock = FixedClock(T0)
    client, store, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]

    with client:
        for uid in (eligible, lost_mssv, disabled):
            res = client.put(
                f"/api/notifications/organizers/{organizer_id}/follow",
                headers=_bearer(tokens.issue(uid).token),  # type: ignore[attr-defined]
                json={"following": True},
            )
            assert res.status_code == 200

    change(engine, lost_mssv, mssv=None)
    change(engine, disabled, status="Disabled")

    service = build_notification_service()
    with transaction(store) as tx:
        result = service.eligible_follower_ids(tx, organizer_id)
    assert result == {eligible}


def test_send_n8_rejects_non_organizer_and_disabled_with_403_on_unknown_event(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    student = account(engine, student=True)
    disabled_org = account(engine, organizer_enabled=True, status="Disabled")

    clock = FixedClock(T0)
    client, _, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    payload = {"subject": "Hello", "body": "Details"}

    with client:
        for uid in (student, disabled_org):
            res = client.post(
                "/api/notifications/events/999999/send",
                headers=_bearer(tokens.issue(uid).token),  # type: ignore[attr-defined]
                json=payload,
            )
            assert res.status_code == 403


def test_mark_read_atomic_update_never_overwrites_concurrent_read_at(engine: Engine) -> None:
    _clear_tables(engine)
    owner_id = account(engine, organizer_enabled=True)
    user_a = account(engine, student=True)
    event_id = _published_event(engine, owner_id)

    clock = FixedClock(T0)
    _, store, _ = _make_client(engine, clock)
    _seed_automatic_notice(store, key="race:read:1", event_id=event_id, recipients={user_a})

    with Session(engine) as db:
        notif_id = db.scalar(select(Notification.id).where(Notification.recipient_id == user_a))
    assert notif_id is not None

    from sqlalchemy import update as sa_update

    from app.auth.repository import IdentityRepository
    from app.auth.service import IdentityService
    from app.notifications.repository import NotificationRepository
    from app.notifications.service import NotificationApplicationService

    earlier = T0
    later = T0 + timedelta(minutes=10)
    principal = tokens_for(clock).issue(user_a)
    caller = principal.claims

    class _RacingRepo(NotificationRepository):
        def mark_read_for_recipient(self, tx, notification_id, recipient_id, read_at):
            with engine.begin() as other_db:
                other_db.execute(
                    sa_update(Notification)
                    .where(Notification.id == notification_id)
                    .values(read_at=earlier)
                )
            return super().mark_read_for_recipient(tx, notification_id, recipient_id, read_at)

    from app.auth.principal import Principal

    later_clock = FixedClock(later)
    identity = IdentityService(store, IdentityRepository(), tokens_for(later_clock), later_clock)
    app_service = NotificationApplicationService(store, _RacingRepo(), identity, later_clock)
    item = app_service.mark_read(
        Principal(caller.user_id, caller.token_id, caller.expires_at),
        notif_id,
    )

    with Session(engine) as db:
        stored_read_at = db.scalar(select(Notification.read_at).where(Notification.id == notif_id))
    assert stored_read_at == earlier
    assert item.read_at is not None
    assert item.read_at == earlier.astimezone(item.read_at.tzinfo)


def test_send_n8_idempotency_key_replays_without_duplicates_and_rejects_mismatch(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    owner_id = account(engine, organizer_enabled=True)
    reg_1 = account(engine, student=True)
    reg_2 = account(engine, student=True)
    late_reg = account(engine, student=True)
    event_id = _published_event(engine, owner_id)
    _seed_participation(
        engine, user_id=reg_1, event_id=event_id, status=ParticipationStatus.REGISTERED
    )
    _seed_participation(
        engine, user_id=reg_2, event_id=event_id, status=ParticipationStatus.REGISTERED
    )

    clock = FixedClock(T0)
    client, _, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    owner_headers = _bearer(tokens.issue(owner_id).token)  # type: ignore[attr-defined]
    payload = {"subject": "Gate update", "body": "Use Gate 2."}

    with client:
        first = client.post(
            f"/api/notifications/events/{event_id}/send",
            headers={**owner_headers, "Idempotency-Key": "n8-retry-1"},
            json=payload,
        )
        assert first.status_code == 200
        assert first.json() == {"recipientCount": 2}

        # Even if roster changes later, replaying the same Idempotency-Key adds 0 rows.
        _seed_participation(
            engine, user_id=late_reg, event_id=event_id, status=ParticipationStatus.REGISTERED
        )
        replay = client.post(
            f"/api/notifications/events/{event_id}/send",
            headers={**owner_headers, "Idempotency-Key": "  n8-retry-1  "},
            json=payload,
        )
        assert replay.status_code == 200
        assert replay.json() == {"recipientCount": 2}

        conflict = client.post(
            f"/api/notifications/events/{event_id}/send",
            headers={**owner_headers, "Idempotency-Key": "n8-retry-1"},
            json={"subject": "Gate update", "body": "Different body."},
        )
        assert conflict.status_code == 409
        assert conflict.json()["error"]["code"] == "outcome_key_conflict"

        blank_key = client.post(
            f"/api/notifications/events/{event_id}/send",
            headers={**owner_headers, "Idempotency-Key": "   "},
            json=payload,
        )
        assert blank_key.status_code == 422

    with Session(engine) as db:
        messages = list(
            db.scalars(select(NotificationMessage).where(NotificationMessage.kind == "N8")).all()
        )
        assert len(messages) == 1
        deliveries = list(
            db.scalars(
                select(Notification.recipient_id).where(Notification.message_id == messages[0].id)
            ).all()
        )
        assert set(deliveries) == {reg_1, reg_2}


def test_broadcast_n9_idempotency_key_replays_without_duplicates_and_rejects_mismatch(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    admin_id = account(engine, admin_enabled=True)
    user_1 = account(engine, student=True)

    clock = FixedClock(T0)
    client, _, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    admin_headers = _bearer(tokens.issue(admin_id).token)  # type: ignore[attr-defined]
    payload = {"subject": "System notice", "body": "All services normal."}

    with Session(engine) as db:
        initial_active = len(
            db.scalars(select(User.id).where(User.status == AccountStatus.ACTIVE.value)).all()
        )
    assert initial_active >= 2

    with client:
        first = client.post(
            "/api/notifications/broadcast",
            headers={**admin_headers, "Idempotency-Key": "n9-retry-1"},
            json=payload,
        )
        assert first.status_code == 200
        assert first.json() == {"recipientCount": initial_active}

        # Creating a new active user before replay must not duplicate or expand the replayed N9.
        late_user = account(engine, student=True)
        replay = client.post(
            "/api/notifications/broadcast",
            headers={**admin_headers, "Idempotency-Key": "n9-retry-1"},
            json=payload,
        )
        assert replay.status_code == 200
        assert replay.json() == {"recipientCount": initial_active}

        conflict = client.post(
            "/api/notifications/broadcast",
            headers={**admin_headers, "Idempotency-Key": "n9-retry-1"},
            json={"subject": "Changed subject", "body": "All services normal."},
        )
        assert conflict.status_code == 409
        assert conflict.json()["error"]["code"] == "outcome_key_conflict"

        blank_key = client.post(
            "/api/notifications/broadcast",
            headers={**admin_headers, "Idempotency-Key": "   "},
            json=payload,
        )
        assert blank_key.status_code == 422

    with Session(engine) as db:
        messages = list(
            db.scalars(select(NotificationMessage).where(NotificationMessage.kind == "N9")).all()
        )
        assert len(messages) == 1
        deliveries = list(
            db.scalars(
                select(Notification.recipient_id).where(Notification.message_id == messages[0].id)
            ).all()
        )
        assert len(deliveries) == initial_active
        assert user_1 in deliveries
        assert late_user not in deliveries


def test_notifications_reject_out_of_range_ids_and_page_with_422(engine: Engine) -> None:
    _clear_tables(engine)
    user_id = account(engine, student=True, organizer_enabled=True)

    clock = FixedClock(T0)
    client, _, ctx = _make_client(engine, clock)
    tokens = ctx["tokens"]
    headers = _bearer(tokens.issue(user_id).token)  # type: ignore[attr-defined]
    huge_id = 99_999_999_999_999_999_999

    with client:
        assert client.get("/api/notifications?page=100001", headers=headers).status_code == 422
        assert client.post(f"/api/notifications/{huge_id}/read", headers=headers).status_code == 422
        assert (
            client.post(
                f"/api/notifications/events/{huge_id}/send",
                headers=headers,
                json={"subject": "Hi", "body": "Body"},
            ).status_code
            == 422
        )
        assert (
            client.put(
                f"/api/notifications/organizers/{huge_id}/follow",
                headers=headers,
                json={"following": True},
            ).status_code
            == 422
        )
