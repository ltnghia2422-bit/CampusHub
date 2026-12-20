"""PostgreSQL integration tests for F07 Admin Event Reviews (CH-301..303, #40-#42, #26, #108)."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from threading import Barrier
from typing import Any

import pytest
from fastapi.testclient import TestClient
from identity_support import account, change, tokens_for
from sqlalchemy import Engine, delete, event, insert, select
from sqlalchemy.orm import Session
from support import START, before_start, event_row

from app.auth.principal import Principal
from app.auth.repository import IdentityRepository
from app.auth.service import IdentityService
from app.core.clock import FixedClock, get_clock
from app.core.database import build_session_factory, get_store
from app.core.errors import ForbiddenError
from app.core.store import SQLAlchemyStore
from app.core.tokens import TokenService, get_token_service
from app.events.reviews import EventReviewRepository, EventReviewService
from app.main import create_app
from app.models.events import (
    Event,
    EventReview,
    EventStatus,
    EventTag,
    ReviewKind,
    ReviewStatus,
    ReviewTag,
    Tag,
)
from app.models.participation import (
    Follow,
    NoticeKind,
    Notification,
    NotificationMessage,
    Participation,
    ParticipationChange,
    ParticipationStatus,
)
from app.notifications.service import build_notification_service

T_REVIEW = before_start(120)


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
        db.execute(delete(ReviewTag))
        db.execute(delete(EventReview))
        db.execute(delete(EventTag))
        db.execute(delete(Event))
        db.execute(delete(Tag))


def _make_client(
    engine: Engine, clock: FixedClock
) -> tuple[TestClient, SQLAlchemyStore, TokenService]:
    store = SQLAlchemyStore(build_session_factory(engine))
    tokens = tokens_for(clock)
    app = create_app(release_task=_NoopReleaseTask())  # type: ignore[arg-type]
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_token_service] = lambda: tokens
    return TestClient(app), store, tokens


def _seed_tag(engine: Engine, name: str) -> int:
    with engine.begin() as db:
        return int(db.execute(insert(Tag).values(name=name).returning(Tag.id)).scalar_one())


def _seed_event(
    engine: Engine,
    owner_id: int,
    *,
    status: EventStatus,
    tag_ids: list[int] | None = None,
    **overrides: Any,
) -> int:
    with engine.begin() as db:
        event_id = int(
            db.execute(
                insert(Event)
                .values(**event_row(owner_id, status=status.value, **overrides))
                .returning(Event.id)
            ).scalar_one()
        )
        for tag_id in tag_ids or []:
            db.execute(insert(EventTag).values(event_id=event_id, tag_id=tag_id))
    return event_id


def _seed_review(
    engine: Engine,
    event_id: int,
    *,
    kind: ReviewKind,
    status: ReviewStatus = ReviewStatus.PENDING_REVIEW,
    submitted_at: datetime = T_REVIEW,
    base_event_version: int = 1,
    tag_ids: list[int] | None = None,
    **overrides: Any,
) -> int:
    values: dict[str, Any] = {
        "event_id": event_id,
        "kind": kind.value,
        "status": status.value,
        "base_event_version": base_event_version,
        "proposed_title": "Proposed Title",
        "proposed_description": "Proposed Description",
        "proposed_location": "Hall A",
        "proposed_starts_at": START,
        "proposed_ends_at": START + timedelta(hours=2),
        "proposed_capacity": 10,
        "proposed_cutoff_at": before_start(72),
        "proposed_image_url": "https://cdn.example.com/banner.png",
        "submitted_at": submitted_at,
        **overrides,
    }
    with engine.begin() as db:
        review_id = int(
            db.execute(insert(EventReview).values(**values).returning(EventReview.id)).scalar_one()
        )
        for tag_id in tag_ids or []:
            db.execute(insert(ReviewTag).values(review_id=review_id, tag_id=tag_id))
    return review_id


def test_review_queue_orders_fifo_filters_by_status_and_kind_and_excludes_invalidated(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    admin_id = account(engine, admin_enabled=True)
    owner_id = account(engine, organizer_enabled=True, full_name="Org Lead")

    e1 = _seed_event(engine, owner_id, status=EventStatus.PENDING_APPROVAL, title="First Event")
    e2 = _seed_event(engine, owner_id, status=EventStatus.PUBLISHED, title="Published Event")
    e3 = _seed_event(engine, owner_id, status=EventStatus.PUBLISHED, title="Invalidated Rev Event")

    r_second = _seed_review(
        engine,
        e2,
        kind=ReviewKind.PUBLISHED_REVISION,
        proposed_title="Updated Published Event",
        submitted_at=T_REVIEW + timedelta(minutes=10),
    )
    r_first = _seed_review(
        engine,
        e1,
        kind=ReviewKind.INITIAL_SUBMISSION,
        proposed_title="First Event",
        submitted_at=T_REVIEW,
    )
    _seed_review(
        engine,
        e3,
        kind=ReviewKind.PUBLISHED_REVISION,
        proposed_title="Stale Invalidated",
        submitted_at=T_REVIEW - timedelta(minutes=5),
        invalidated_at=T_REVIEW,
    )

    clock = FixedClock(T_REVIEW + timedelta(hours=1))
    client, _, tokens = _make_client(engine, clock)
    headers = _bearer(tokens.issue(admin_id).token)

    with client:
        res = client.get("/api/admin/reviews", headers=headers)
        assert res.status_code == 200
        body = res.json()
        assert body["total"] == 2
        assert body["page"] == 1
        assert body["pageSize"] == 10
        assert [item["id"] for item in body["items"]] == [r_first, r_second]
        assert [item["kind"] for item in body["items"]] == [
            "InitialSubmission",
            "PublishedRevision",
        ]
        assert body["items"][0]["ownerName"] == "Org Lead"
        assert body["items"][0]["submittedAt"].endswith("+07:00")

        only_rev = client.get("/api/admin/reviews?kind=PublishedRevision", headers=headers)
        assert only_rev.status_code == 200
        assert [item["id"] for item in only_rev.json()["items"]] == [r_second]

        only_approved = client.get("/api/admin/reviews?status=Approved", headers=headers)
        assert only_approved.status_code == 200
        assert only_approved.json()["items"] == []


def test_review_details_returns_current_and_proposed_with_tags_and_marks_in_review_non_exclusively(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    admin_id = account(engine, admin_enabled=True, full_name="Reviewer One")
    owner_id = account(engine, organizer_enabled=True, full_name="Club Host")
    t_old = _seed_tag(engine, "DRL")
    t_new = _seed_tag(engine, "Workshop")

    event_id = _seed_event(
        engine,
        owner_id,
        status=EventStatus.PUBLISHED,
        title="Original Title",
        location="Room 101",
        capacity=20,
        tag_ids=[t_old],
    )
    prior_id = _seed_review(
        engine,
        event_id,
        kind=ReviewKind.INITIAL_SUBMISSION,
        status=ReviewStatus.APPROVED,
        submitted_at=T_REVIEW - timedelta(days=1),
        reviewer_id=admin_id,
        decision_note="Initial approved",
        decided_at=T_REVIEW - timedelta(hours=20),
        proposed_title="Original Title",
        tag_ids=[t_old],
    )
    rev_id = _seed_review(
        engine,
        event_id,
        kind=ReviewKind.PUBLISHED_REVISION,
        status=ReviewStatus.PENDING_REVIEW,
        submitted_at=T_REVIEW,
        proposed_title="Revised Title",
        proposed_location="Main Auditorium",
        proposed_capacity=30,
        tag_ids=[t_old, t_new],
    )

    clock = FixedClock(T_REVIEW + timedelta(hours=1))
    client, _, tokens = _make_client(engine, clock)
    headers = _bearer(tokens.issue(admin_id).token)

    with client:
        assert client.get("/api/admin/reviews/999999", headers=headers).status_code == 404

        detail_plain = client.get(f"/api/admin/reviews/{rev_id}", headers=headers)
        assert detail_plain.status_code == 200
        d1 = detail_plain.json()
        assert d1["status"] == "PendingReview"
        assert d1["version"] == 1
        assert d1["currentEvent"]["title"] == "Original Title"
        assert d1["currentEvent"]["location"] == "Room 101"
        assert [t["name"] for t in d1["currentEvent"]["tags"]] == ["DRL"]
        assert d1["proposedEvent"]["title"] == "Revised Title"
        assert d1["proposedEvent"]["location"] == "Main Auditorium"
        assert d1["proposedEvent"]["capacity"] == 30
        assert [t["name"] for t in d1["proposedEvent"]["tags"]] == ["DRL", "Workshop"]
        assert [h["id"] for h in d1["history"]] == [prior_id, rev_id]
        assert d1["history"][0]["reviewerName"] == "Reviewer One"

        marked = client.get(f"/api/admin/reviews/{rev_id}?markInReview=true", headers=headers)
        assert marked.status_code == 200
        d2 = marked.json()
        assert d2["status"] == "InReview"
        # Non-exclusive InReview mark MUST NOT bump optimistic lock version.
        assert d2["version"] == 1

        # Calling again remains InReview with version still 1.
        marked_again = client.get(f"/api/admin/reviews/{rev_id}?markInReview=true", headers=headers)
        assert marked_again.status_code == 200
        assert marked_again.json()["status"] == "InReview"
        assert marked_again.json()["version"] == 1


def _seed_follow(engine: Engine, follower_id: int, organizer_id: int) -> None:
    with engine.begin() as db:
        db.execute(
            insert(Follow).values(
                follower_id=follower_id,
                organizer_id=organizer_id,
                created_at=T_REVIEW,
            )
        )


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
                requested_at=T_REVIEW,
                changed_at=T_REVIEW,
            )
        )


def _notice_rows(engine: Engine) -> list[tuple[int, str, str]]:
    with Session(engine) as db:
        rows = db.execute(
            select(
                Notification.recipient_id,
                NotificationMessage.kind,
                NotificationMessage.outcome_key,
            )
            .join(NotificationMessage, Notification.message_id == NotificationMessage.id)
            .order_by(Notification.id.asc())
        ).all()
    return [(r[0], r[1], r[2]) for r in rows]


def test_approve_initial_submission_publishes_event_and_sends_n5_and_n7_once(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    admin_id = account(engine, admin_enabled=True)
    owner_id = account(engine, organizer_enabled=True)
    follower_eligible = account(engine, student=True)
    follower_no_mssv = account(engine, student=False)
    follower_disabled = account(engine, student=True, status="Disabled")
    for follower in (follower_eligible, follower_no_mssv, follower_disabled):
        _seed_follow(engine, follower, owner_id)

    tag_id = _seed_tag(engine, "DRL")
    event_id = _seed_event(
        engine,
        owner_id,
        status=EventStatus.PENDING_APPROVAL,
        title="Draft Title",
    )
    review_id = _seed_review(
        engine,
        event_id,
        kind=ReviewKind.INITIAL_SUBMISSION,
        proposed_title="Published Launch",
        proposed_capacity=50,
        tag_ids=[tag_id],
    )

    clock = FixedClock(before_start(96))
    client, _, tokens = _make_client(engine, clock)
    headers = _bearer(tokens.issue(admin_id).token)

    with client:
        res = client.post(
            f"/api/admin/reviews/{review_id}/decision",
            headers=headers,
            json={"expectedVersion": 1, "approve": True, "note": "  Approved for launch  "},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["reviewId"] == review_id
        assert body["eventId"] == event_id
        assert body["kind"] == "InitialSubmission"
        assert body["reviewStatus"] == "Approved"
        assert body["reviewVersion"] == 2
        assert body["eventStatus"] == "Published"
        assert body["eventVersion"] == 2
        assert body["decisionNote"] == "Approved for launch"
        assert body["decidedAt"].endswith("+07:00")

    with Session(engine) as db:
        ev = db.get_one(Event, event_id)
        rev = db.get_one(EventReview, review_id)
        ev_tags = list(
            db.scalars(select(EventTag.tag_id).where(EventTag.event_id == event_id)).all()
        )
    assert ev.status == EventStatus.PUBLISHED.value
    assert ev.title == "Published Launch"
    assert ev.capacity == 50
    assert ev.version == 2
    assert ev_tags == [tag_id]
    assert rev.reviewer_id == admin_id
    assert rev.decision_note == "Approved for launch"
    assert rev.decided_at is not None

    notices = _notice_rows(engine)
    assert notices == [
        (owner_id, NoticeKind.N5.value, f"review:{review_id}:N5"),
        (follower_eligible, NoticeKind.N7.value, f"event_first_publish:{event_id}:N7"),
    ]


def test_reject_initial_and_reject_revision_send_n6_and_preserve_published_event(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    admin_id = account(engine, admin_enabled=True)
    owner_id = account(engine, organizer_enabled=True)

    e_init = _seed_event(engine, owner_id, status=EventStatus.PENDING_APPROVAL, title="Init Event")
    r_init = _seed_review(engine, e_init, kind=ReviewKind.INITIAL_SUBMISSION)

    e_pub = _seed_event(
        engine, owner_id, status=EventStatus.PUBLISHED, title="Live Event", capacity=25
    )
    r_rev = _seed_review(
        engine,
        e_pub,
        kind=ReviewKind.PUBLISHED_REVISION,
        proposed_title="Bad Edit",
        proposed_capacity=100,
    )

    clock = FixedClock(before_start(96))
    client, _, tokens = _make_client(engine, clock)
    headers = _bearer(tokens.issue(admin_id).token)

    with client:
        res1 = client.post(
            f"/api/admin/reviews/{r_init}/decision",
            headers=headers,
            json={"expectedVersion": 1, "approve": False, "note": "Missing agenda"},
        )
        assert res1.status_code == 200
        assert res1.json()["reviewStatus"] == "Rejected"
        assert res1.json()["eventStatus"] == "Rejected"

        res2 = client.post(
            f"/api/admin/reviews/{r_rev}/decision",
            headers=headers,
            json={"expectedVersion": 1, "approve": False, "note": "Unverified venue"},
        )
        assert res2.status_code == 200
        assert res2.json()["reviewStatus"] == "Rejected"
        assert res2.json()["eventStatus"] == "Published"
        assert res2.json()["eventVersion"] == 1

    with Session(engine) as db:
        live = db.get_one(Event, e_pub)
    assert live.status == EventStatus.PUBLISHED.value
    assert live.title == "Live Event"
    assert live.capacity == 25
    assert live.version == 1

    assert _notice_rows(engine) == [
        (owner_id, NoticeKind.N6.value, f"review:{r_init}:N6"),
        (owner_id, NoticeKind.N6.value, f"review:{r_rev}:N6"),
    ]


def test_approve_published_revision_updates_fields_and_tags_sends_n5_and_n3_without_n7(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    admin_id = account(engine, admin_enabled=True)
    owner_id = account(engine, organizer_enabled=True)
    follower = account(engine, student=True)
    reg_1 = account(engine, student=True)
    reg_2 = account(engine, student=True)
    pending_1 = account(engine, student=False)
    pending_2 = account(engine, student=False)
    _seed_follow(engine, follower, owner_id)

    t_old = _seed_tag(engine, "DRL")
    t_new = _seed_tag(engine, "Career")
    event_id = _seed_event(
        engine,
        owner_id,
        status=EventStatus.PUBLISHED,
        title="Old Title",
        location="Old Room",
        capacity=10,
        tag_ids=[t_old],
    )
    for uid in (reg_1, reg_2):
        _seed_participation(
            engine, user_id=uid, event_id=event_id, status=ParticipationStatus.REGISTERED
        )
    for uid in (pending_1, pending_2):
        _seed_participation(
            engine, user_id=uid, event_id=event_id, status=ParticipationStatus.PENDING_CONFIRMATION
        )

    # proposed_capacity == 2 matches registered_count (2) even though 2 more are PendingConfirmation
    rev_id = _seed_review(
        engine,
        event_id,
        kind=ReviewKind.PUBLISHED_REVISION,
        proposed_title="New Title",
        proposed_description="Updated description",
        proposed_location="New Auditorium",
        proposed_capacity=2,
        proposed_starts_at=START + timedelta(hours=1),
        proposed_ends_at=START + timedelta(hours=3),
        proposed_cutoff_at=before_start(48),
        proposed_image_url="https://cdn.example.com/updated.png",
        tag_ids=[t_new],
    )

    clock = FixedClock(before_start(96))
    client, _, tokens = _make_client(engine, clock)
    headers = _bearer(tokens.issue(admin_id).token)

    with client:
        res = client.post(
            f"/api/admin/reviews/{rev_id}/decision",
            headers=headers,
            json={"expectedVersion": 1, "approve": True, "note": "Revision approved"},
        )
        assert res.status_code == 200
        assert res.json()["eventVersion"] == 2
        assert res.json()["reviewStatus"] == "Approved"

    with Session(engine) as db:
        ev = db.get_one(Event, event_id)
        ev_tags = list(
            db.scalars(select(EventTag.tag_id).where(EventTag.event_id == event_id)).all()
        )
    assert ev.title == "New Title"
    assert ev.description == "Updated description"
    assert ev.location == "New Auditorium"
    assert ev.capacity == 2
    assert ev.starts_at == START + timedelta(hours=1)
    assert ev.ends_at == START + timedelta(hours=3)
    assert ev.cutoff_at == before_start(48)
    assert ev.image_url == "https://cdn.example.com/updated.png"
    assert ev_tags == [t_new]

    notices = _notice_rows(engine)
    assert notices[0] == (owner_id, NoticeKind.N5.value, f"review:{rev_id}:N5")
    n3_recipients = {uid for uid, kind, _ in notices if kind == NoticeKind.N3.value}
    assert n3_recipients == {reg_1, reg_2}
    assert all(kind != NoticeKind.N7.value for _, kind, _ in notices)


def test_decide_review_rejects_capacity_cutoff_invalidated_and_stale_version(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    admin_id = account(engine, admin_enabled=True)
    owner_id = account(engine, organizer_enabled=True)
    reg_1 = account(engine, student=True)
    reg_2 = account(engine, student=True)

    # 1) Revision with proposed_capacity < Registered -> 409
    e_cap = _seed_event(engine, owner_id, status=EventStatus.PUBLISHED, capacity=10)
    for uid in (reg_1, reg_2):
        _seed_participation(
            engine, user_id=uid, event_id=e_cap, status=ParticipationStatus.REGISTERED
        )
    r_cap = _seed_review(engine, e_cap, kind=ReviewKind.PUBLISHED_REVISION, proposed_capacity=1)

    # 2) InitialSubmission past cutoff -> 409
    e_cut = _seed_event(engine, owner_id, status=EventStatus.PENDING_APPROVAL)
    r_cut = _seed_review(
        engine, e_cut, kind=ReviewKind.INITIAL_SUBMISSION, proposed_cutoff_at=before_start(72)
    )

    # 3) Invalidated revision -> 409
    e_inv = _seed_event(engine, owner_id, status=EventStatus.PUBLISHED)
    r_inv = _seed_review(engine, e_inv, kind=ReviewKind.PUBLISHED_REVISION, invalidated_at=T_REVIEW)

    clock = FixedClock(before_start(96))
    client, _, tokens = _make_client(engine, clock)
    headers = _bearer(tokens.issue(admin_id).token)

    with client:
        # Blank note -> 422 for both approve & reject
        for approve in (True, False):
            assert (
                client.post(
                    f"/api/admin/reviews/{r_cap}/decision",
                    headers=headers,
                    json={"expectedVersion": 1, "approve": approve, "note": "   "},
                ).status_code
                == 422
            )

        # Wrong expectedVersion -> 409
        stale = client.post(
            f"/api/admin/reviews/{r_cap}/decision",
            headers=headers,
            json={"expectedVersion": 2, "approve": True, "note": "ok"},
        )
        assert stale.status_code == 409
        assert stale.json()["error"]["code"] == "review_conflict"

        # Capacity below registered -> 409
        cap_err = client.post(
            f"/api/admin/reviews/{r_cap}/decision",
            headers=headers,
            json={"expectedVersion": 1, "approve": True, "note": "shrink"},
        )
        assert cap_err.status_code == 409
        assert cap_err.json()["error"]["code"] == "capacity_below_registered"

        # Invalidated revision -> 409 (both approve and reject)
        for approve in (True, False):
            inv_err = client.post(
                f"/api/admin/reviews/{r_inv}/decision",
                headers=headers,
                json={"expectedVersion": 1, "approve": approve, "note": "late"},
            )
            assert inv_err.status_code == 409
            assert inv_err.json()["error"]["code"] == "review_invalidated"

        # Cutoff passed -> 409 (re-issue token after advancing clock by 24h)
        clock.set(before_start(72))
        fresh_headers = _bearer(tokens.issue(admin_id).token)
        cut_err = client.post(
            f"/api/admin/reviews/{r_cut}/decision",
            headers=fresh_headers,
            json={"expectedVersion": 1, "approve": True, "note": "too late"},
        )
        assert cut_err.status_code == 409
        assert cut_err.json()["error"]["code"] == "cutoff_passed"

    with Session(engine) as db:
        assert db.get_one(Event, e_cap).capacity == 10
        assert db.get_one(Event, e_cut).status == EventStatus.PENDING_APPROVAL.value
        for rev_id in (r_cap, r_cut, r_inv):
            rev = db.get_one(EventReview, rev_id)
            assert rev.status == ReviewStatus.PENDING_REVIEW.value
            assert rev.version == 1
            assert rev.reviewer_id is None
    assert _notice_rows(engine) == []


def test_decide_review_concurrent_dual_admin_allows_only_one_decision(engine: Engine) -> None:
    _clear_tables(engine)
    admin_1 = account(engine, admin_enabled=True)
    admin_2 = account(engine, admin_enabled=True)
    owner_id = account(engine, organizer_enabled=True)
    follower = account(engine, student=True)
    _seed_follow(engine, follower, owner_id)

    event_id = _seed_event(engine, owner_id, status=EventStatus.PENDING_APPROVAL)
    review_id = _seed_review(engine, event_id, kind=ReviewKind.INITIAL_SUBMISSION)

    clock = FixedClock(before_start(96))
    barrier = Barrier(2, timeout=20)

    def _decide(client: TestClient, admin_id: int, headers: dict[str, str]) -> int:
        barrier.wait()
        res = client.post(
            f"/api/admin/reviews/{review_id}/decision",
            headers=headers,
            json={"expectedVersion": 1, "approve": True, "note": f"By admin {admin_id}"},
        )
        return res.status_code

    # FastAPI builds route metadata lazily. Finish setup before racing the decisions (#177).
    first, _, tokens_1 = _make_client(engine, clock)
    second, _, tokens_2 = _make_client(engine, clock)
    headers_1 = _bearer(tokens_1.issue(admin_1).token)
    headers_2 = _bearer(tokens_2.issue(admin_2).token)
    with first, second:
        for client, headers in ((first, headers_1), (second, headers_2)):
            assert client.get("/api/admin/reviews", headers=headers).status_code == 200
        with ThreadPoolExecutor(2) as pool:
            f1 = pool.submit(_decide, first, admin_1, headers_1)
            f2 = pool.submit(_decide, second, admin_2, headers_2)
            statuses = sorted([f1.result(timeout=30), f2.result(timeout=30)])

    assert statuses == [200, 409]
    with Session(engine) as db:
        rev = db.get_one(EventReview, review_id)
    assert rev.version == 2
    assert rev.status == ReviewStatus.APPROVED.value
    assert _notice_rows(engine) == [
        (owner_id, NoticeKind.N5.value, f"review:{review_id}:N5"),
        (follower, NoticeKind.N7.value, f"event_first_publish:{event_id}:N7"),
    ]


def test_decide_review_rechecks_admin_after_lock(engine: Engine) -> None:
    _clear_tables(engine)
    admin_id = account(engine, admin_enabled=True)
    owner_id = account(engine, organizer_enabled=True)
    event_id = _seed_event(engine, owner_id, status=EventStatus.PENDING_APPROVAL)
    review_id = _seed_review(engine, event_id, kind=ReviewKind.INITIAL_SUBMISSION)

    clock = FixedClock(before_start(96))
    store = SQLAlchemyStore(build_session_factory(engine))
    tokens = tokens_for(clock)
    issued = tokens.issue(admin_id)
    principal = Principal(issued.claims.user_id, issued.claims.token_id, issued.claims.expires_at)

    class _RevokingLockRepo(EventReviewRepository):
        def lock_event(self, tx, ev_id):
            row = super().lock_event(tx, ev_id)
            change(engine, admin_id, admin_enabled=False)
            return row

    identity = IdentityService(store, IdentityRepository(), tokens, clock)
    service = EventReviewService(
        store=store,
        repo=_RevokingLockRepo(),
        identity=identity,
        notifications=build_notification_service(),
        clock=clock,
    )

    import pytest

    with pytest.raises(ForbiddenError):
        service.decide_review(principal, review_id, expected_version=1, approve=True, note="Go")

    with Session(engine) as db:
        ev = db.get_one(Event, event_id)
        rev = db.get_one(EventReview, review_id)
    assert ev.status == EventStatus.PENDING_APPROVAL.value
    assert rev.status == ReviewStatus.PENDING_REVIEW.value
    assert _notice_rows(engine) == []


def test_CH_303_admin_reviews_auth_matrix(engine: Engine) -> None:
    _clear_tables(engine)
    admin_id = account(engine, admin_enabled=True)
    disabled_admin = account(engine, admin_enabled=True, status="Disabled")
    organizer_id = account(engine, organizer_enabled=True)
    student_id = account(engine, student=True)
    regular_user = account(engine, student=False)

    event_id = _seed_event(engine, organizer_id, status=EventStatus.PENDING_APPROVAL)
    review_id = _seed_review(engine, event_id, kind=ReviewKind.INITIAL_SUBMISSION)

    clock = FixedClock(before_start(96))
    client, _, tokens = _make_client(engine, clock)
    decision_body = {"expectedVersion": 1, "approve": True, "note": "Check auth"}

    with client:
        # Visitor (no Bearer) -> 401 on every endpoint
        assert client.get("/api/admin/reviews").status_code == 401
        assert client.get(f"/api/admin/reviews/{review_id}").status_code == 401
        assert (
            client.post(f"/api/admin/reviews/{review_id}/decision", json=decision_body).status_code
            == 401
        )

        # Non-admins and Disabled Admin -> 403 on every endpoint
        for uid in (regular_user, student_id, organizer_id, disabled_admin):
            hdrs = _bearer(tokens.issue(uid).token)
            assert client.get("/api/admin/reviews", headers=hdrs).status_code == 403
            assert client.get(f"/api/admin/reviews/{review_id}", headers=hdrs).status_code == 403
            assert (
                client.post(
                    f"/api/admin/reviews/{review_id}/decision",
                    headers=hdrs,
                    json=decision_body,
                ).status_code
                == 403
            )

        # Active Admin -> 200 on every endpoint
        admin_hdrs = _bearer(tokens.issue(admin_id).token)
        assert client.get("/api/admin/reviews", headers=admin_hdrs).status_code == 200
        assert client.get(f"/api/admin/reviews/{review_id}", headers=admin_hdrs).status_code == 200
        assert (
            client.post(
                f"/api/admin/reviews/{review_id}/decision",
                headers=admin_hdrs,
                json=decision_body,
            ).status_code
            == 200
        )


def test_review_queue_defaults_to_open_reviews_excluding_old_decided_rows(engine: Engine) -> None:
    _clear_tables(engine)
    admin_id = account(engine, admin_enabled=True)
    owner_id = account(engine, organizer_enabled=True)

    e_decided = _seed_event(engine, owner_id, status=EventStatus.PUBLISHED, title="Old Approved")
    e_open = _seed_event(engine, owner_id, status=EventStatus.PENDING_APPROVAL, title="New Open")
    e_inv = _seed_event(engine, owner_id, status=EventStatus.PUBLISHED, title="Invalidated")

    r_old = _seed_review(
        engine,
        e_decided,
        kind=ReviewKind.INITIAL_SUBMISSION,
        status=ReviewStatus.APPROVED,
        submitted_at=T_REVIEW - timedelta(days=2),
        reviewer_id=admin_id,
        decision_note="Done long ago",
        decided_at=T_REVIEW - timedelta(days=1),
    )
    r_open = _seed_review(
        engine,
        e_open,
        kind=ReviewKind.INITIAL_SUBMISSION,
        status=ReviewStatus.PENDING_REVIEW,
        submitted_at=T_REVIEW,
    )
    r_inv = _seed_review(
        engine,
        e_inv,
        kind=ReviewKind.PUBLISHED_REVISION,
        status=ReviewStatus.PENDING_REVIEW,
        submitted_at=T_REVIEW - timedelta(hours=1),
        invalidated_at=T_REVIEW,
    )

    clock = FixedClock(T_REVIEW + timedelta(hours=1))
    client, _, tokens = _make_client(engine, clock)
    headers = _bearer(tokens.issue(admin_id).token)

    with client:
        default_res = client.get("/api/admin/reviews", headers=headers)
        assert default_res.status_code == 200
        assert [item["id"] for item in default_res.json()["items"]] == [r_open]

        with_decided = client.get("/api/admin/reviews?includeDecided=true", headers=headers)
        assert with_decided.status_code == 200
        assert [item["id"] for item in with_decided.json()["items"]] == [r_old, r_open]

        with_inv = client.get("/api/admin/reviews?includeInvalidated=true", headers=headers)
        assert with_inv.status_code == 200
        assert [item["id"] for item in with_inv.json()["items"]] == [r_inv, r_open]

        only_approved = client.get("/api/admin/reviews?status=Approved", headers=headers)
        assert only_approved.status_code == 200
        assert [item["id"] for item in only_approved.json()["items"]] == [r_old]


def test_mark_in_review_allows_subsequent_decision_and_ignores_finalized_rows(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    admin_id = account(engine, admin_enabled=True)
    owner_id = account(engine, organizer_enabled=True)

    e1 = _seed_event(engine, owner_id, status=EventStatus.PENDING_APPROVAL)
    r_open = _seed_review(engine, e1, kind=ReviewKind.INITIAL_SUBMISSION)

    e2 = _seed_event(engine, owner_id, status=EventStatus.PUBLISHED)
    r_done = _seed_review(
        engine,
        e2,
        kind=ReviewKind.INITIAL_SUBMISSION,
        status=ReviewStatus.APPROVED,
        reviewer_id=admin_id,
        decision_note="Already approved",
        decided_at=T_REVIEW,
    )

    clock = FixedClock(before_start(96))
    client, _, tokens = _make_client(engine, clock)
    headers = _bearer(tokens.issue(admin_id).token)

    with client:
        marked = client.get(f"/api/admin/reviews/{r_open}?markInReview=true", headers=headers)
        assert marked.status_code == 200
        assert marked.json()["status"] == "InReview"
        assert marked.json()["version"] == 1

        decided = client.post(
            f"/api/admin/reviews/{r_open}/decision",
            headers=headers,
            json={"expectedVersion": 1, "approve": True, "note": "Approved after review"},
        )
        assert decided.status_code == 200
        assert decided.json()["reviewStatus"] == "Approved"

        # Deciding again returns 409 review_conflict
        again = client.post(
            f"/api/admin/reviews/{r_open}/decision",
            headers=headers,
            json={"expectedVersion": 2, "approve": False, "note": "Cannot redo"},
        )
        assert again.status_code == 409
        assert again.json()["error"]["code"] == "review_conflict"

        # markInReview on finalized review leaves status unchanged
        still_done = client.get(f"/api/admin/reviews/{r_done}?markInReview=true", headers=headers)
        assert still_done.status_code == 200
        assert still_done.json()["status"] == "Approved"


def test_published_revision_cutoff_and_event_state_conflict_preserve_db_rows(
    engine: Engine,
) -> None:
    _clear_tables(engine)
    admin_id = account(engine, admin_enabled=True)
    owner_id = account(engine, organizer_enabled=True)

    # Case A: event.cutoff_at passed while proposed_cutoff_at is still in future
    e_old_cut = _seed_event(
        engine, owner_id, status=EventStatus.PUBLISHED, cutoff_at=before_start(96)
    )
    r_old_cut = _seed_review(
        engine,
        e_old_cut,
        kind=ReviewKind.PUBLISHED_REVISION,
        proposed_cutoff_at=before_start(48),
    )

    # Case B: proposed_cutoff_at passed while event.cutoff_at is still in future
    e_new_cut = _seed_event(
        engine, owner_id, status=EventStatus.PUBLISHED, cutoff_at=before_start(48)
    )
    r_new_cut = _seed_review(
        engine,
        e_new_cut,
        kind=ReviewKind.PUBLISHED_REVISION,
        proposed_cutoff_at=before_start(96),
    )

    # Case C: Cancelled event cannot approve or reject revision
    e_cancelled = _seed_event(
        engine,
        owner_id,
        status=EventStatus.CANCELLED,
        cancelled_at=T_REVIEW,
        cancellation_reason="Storm",
    )
    r_cancelled = _seed_review(engine, e_cancelled, kind=ReviewKind.PUBLISHED_REVISION)

    clock = FixedClock(before_start(90))
    client, _, tokens = _make_client(engine, clock)
    headers = _bearer(tokens.issue(admin_id).token)

    with client:
        for rev_id in (r_old_cut, r_new_cut):
            res = client.post(
                f"/api/admin/reviews/{rev_id}/decision",
                headers=headers,
                json={"expectedVersion": 1, "approve": True, "note": "Late revision"},
            )
            assert res.status_code == 409
            assert res.json()["error"]["code"] == "cutoff_passed"

        for approve in (True, False):
            res = client.post(
                f"/api/admin/reviews/{r_cancelled}/decision",
                headers=headers,
                json={"expectedVersion": 1, "approve": approve, "note": "Cancelled event"},
            )
            assert res.status_code == 409
            assert res.json()["error"]["code"] == "event_state_conflict"

    with Session(engine) as db:
        for rev_id in (r_old_cut, r_new_cut, r_cancelled):
            rev = db.get_one(EventReview, rev_id)
            assert rev.status == ReviewStatus.PENDING_REVIEW.value
            assert rev.version == 1
            assert rev.reviewer_id is None
    assert _notice_rows(engine) == []


class InjectedN5Error(RuntimeError):
    pass


def _revision_snapshot(db):
    # Force a new PostgreSQL connection for the independent rollback check.
    db.dispose()
    with db.connect() as c:
        return {
            m.__tablename__: c.execute(select(m.__table__).order_by(*m.__table__.primary_key)).all()
            for m in (
                Event,
                EventReview,
                EventTag,
                ReviewTag,
                Participation,
                ParticipationChange,
                NotificationMessage,
                Notification,
            )
        }


@pytest.mark.parametrize("fault", [False, True], ids=["control", "rollback"])
def test_TC_95_C(engine: Engine, fault: bool, record_testsuite_property) -> None:
    _clear_tables(engine)
    admin = account(engine, admin_enabled=True)
    owner = account(engine, organizer_enabled=True)
    users = [account(engine, student=True) for _ in range(2)]
    tags = [_seed_tag(engine, "Career")]
    eid = _seed_event(
        engine,
        owner,
        status=EventStatus.PUBLISHED,
        version=3,
        capacity=4,
        location="Room A",
        tag_ids=tags,
    )
    for uid in users:
        _seed_participation(
            engine,
            user_id=uid,
            event_id=eid,
            status=ParticipationStatus.REGISTERED,
        )
    rid = _seed_review(
        engine,
        eid,
        kind=ReviewKind.PUBLISHED_REVISION,
        base_event_version=3,
        version=1,
        proposed_capacity=4,
        proposed_location="Room B",
        proposed_title="T",
        proposed_description="D",
        proposed_image_url=None,
        tag_ids=tags,
    )
    clock = FixedClock(before_start(72) - timedelta(seconds=1))
    client, _, tokens = _make_client(engine, clock)
    headers = _bearer(tokens.issue(admin).token)
    with engine.begin() as conn:
        mid = conn.scalar(
            insert(NotificationMessage)
            .values(
                outcome_key=f"prior:{eid}",
                kind="N1",
                event_id=eid,
                subject="Prior registration",
                body="Existing notice",
            )
            .returning(NotificationMessage.id)
        )
        conn.execute(insert(Notification).values(message_id=mid, recipient_id=users[0]))
    before = _revision_snapshot(engine)
    assert len(before[Notification.__tablename__]) == 1
    hits = []
    seen = set()

    def hook(conn, cursor, stmt, params, context, many):
        if not context.isinsert or context.compiled.statement.table.name != "notifications":
            return
        row = conn.execute(
            select(Notification.id, NotificationMessage.outcome_key)
            .join(
                NotificationMessage,
                Notification.message_id == NotificationMessage.id,
            )
            .where(Notification.recipient_id == owner, NotificationMessage.kind == "N5")
        ).one_or_none()
        if row and row.id not in seen:
            assert row.outcome_key == f"review:{rid}:N5"
            seen.add(row.id)
            xid = conn.exec_driver_sql("select txid_current()").scalar_one()
            hits.append((eid, rid, owner, row.id, row.outcome_key, xid))
            print("N5 hook (event, review, owner, notification, outcome, txid)", hits[-1])
            if fault:
                raise InjectedN5Error("after owner N5")

    with client:

        def approve():
            return client.post(
                f"/api/admin/reviews/{rid}/decision",
                headers=headers,
                json={
                    "expectedVersion": 1,
                    "approve": True,
                    "note": "Schedule and venue checked",
                },
            )

        event.listen(engine, "after_cursor_execute", hook)
        try:
            if fault:
                with pytest.raises(InjectedN5Error, match="after owner N5"):
                    approve()
            else:
                result = approve()
                assert result.status_code == 200, result.text
                assert result.json()["eventVersion"] == 4
                assert result.json()["reviewStatus"] == "Approved"
        finally:
            event.remove(engine, "after_cursor_execute", hook)
    assert len(hits) == 1
    variant = "rollback" if fault else "control"
    for label, value in zip(
        ("event", "review", "owner", "notification", "outcome", "txid"), hits[0], strict=True
    ):
        record_testsuite_property(f"TC95C.{variant}.{label}", str(value))
    after = _revision_snapshot(engine)
    if fault:
        assert after == before
    else:
        assert after[Event.__tablename__][0].location == "Room B"
        assert sorted((u, k) for u, k, _ in _notice_rows(engine)) == sorted(
            [(users[0], "N1"), (owner, "N5"), *((u, "N3") for u in users)]
        )
