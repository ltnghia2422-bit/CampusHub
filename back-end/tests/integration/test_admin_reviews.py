"""PostgreSQL integration tests for F07 Admin Event Reviews (CH-301..303, #40-#42, #26, #108)."""

from datetime import datetime, timedelta
from typing import Any

from fastapi.testclient import TestClient
from identity_support import account, tokens_for
from sqlalchemy import Engine, delete, insert
from support import START, before_start, event_row

from app.core.clock import FixedClock, get_clock
from app.core.database import build_session_factory, get_store
from app.core.store import SQLAlchemyStore
from app.core.tokens import TokenService, get_token_service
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
from app.models.participation import Follow, Notification, NotificationMessage, Participation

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
