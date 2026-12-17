"""Unit tests for EventService (F02 discovery, F03 lifecycle, allowed_actions, UC-09)."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta

import pytest

from app.core.clock import FixedClock
from app.events.schemas import (
    EventCreate,
    EventFilter,
    EventSortBy,
    EventStatus,
    EventUpdate,
    ReviewKind,
    ReviewStatus,
)
from app.events.service import (
    EventConflictError,
    EventForbiddenError,
    EventNotFoundError,
    EventRecord,
    EventService,
    EventValidationError,
    ParticipationRecord,
    ReviewRecord,
    resolve_and_validate_cutoff,
)
from app.events.tags import TagRecord

BASE_NOW = datetime(2026, 12, 15, 10, 0, tzinfo=UTC)


@dataclass
class FakePrincipal:
    user_id: int
    student_id: str | None = "24127463"
    organizer: bool = False

    def can_organize(self) -> bool:
        return self.organizer


class FakeIdentity:
    def require_organizer(self, principal: FakePrincipal) -> None:
        if not principal.can_organize():
            raise EventForbiddenError("Organizer privilege required.")

    def require_owner(self, principal: FakePrincipal, owner_id: int) -> None:
        if principal.user_id != owner_id:
            raise EventForbiddenError("Not the event owner.")


class FakeNotifications:
    def __init__(self) -> None:
        self.sent: list[dict[str, object]] = []

    def record_outcome(
        self,
        tx: object,
        *,
        idempotency_key: str,
        recipient_user_ids: list[int],
        kind: str,
        event_id: int,
        message: str,
    ) -> None:
        self.sent.append(
            {
                "key": idempotency_key,
                "recipients": list(recipient_user_ids),
                "kind": kind,
                "event_id": event_id,
                "message": message,
            }
        )


class FakeEventRepository:
    def __init__(self) -> None:
        self.events: dict[int, EventRecord] = {}
        self.tags: dict[int, TagRecord] = {
            1: TagRecord(1, "DRL", BASE_NOW),
            2: TagRecord(2, "Workshop", BASE_NOW),
            3: TagRecord(3, "Technology", BASE_NOW),
        }
        self.reviews: dict[int, list[ReviewRecord]] = {}
        self.participations: dict[tuple[int, int], ParticipationRecord] = {}
        self.follows: set[tuple[int, int]] = set()
        self._next_event_id = 1
        self._next_review_id = 1
        self.committed = 0

    def add_event(self, record: EventRecord) -> EventRecord:
        self.events[record.id] = record
        self._next_event_id = max(self._next_event_id, record.id + 1)
        return record

    def discover_published(
        self,
        *,
        filter_params: EventFilter,
        now: datetime,
        limit: int,
        offset: int,
    ) -> tuple[list[EventRecord], int]:
        items = [e for e in self.events.values() if e.status == EventStatus.PUBLISHED]
        if filter_params.q:
            q_low = filter_params.q.lower()
            items = [e for e in items if q_low in e.title.lower() or q_low in e.description.lower()]
        if filter_params.start_date is not None:
            items = [e for e in items if e.starts_at.date() >= filter_params.start_date]
        if filter_params.end_date is not None:
            items = [e for e in items if e.starts_at.date() <= filter_params.end_date]
        if filter_params.organizer_id is not None:
            items = [e for e in items if e.owner_id == filter_params.organizer_id]
        if filter_params.available:
            items = [e for e in items if e.cutoff_at > now and e.registered_count < e.capacity]
        for tid in filter_params.tag_ids:
            items = [e for e in items if any(t.id == tid for t in e.tags)]
        for tname in filter_params.tag_names:
            tlow = tname.strip().lower()
            items = [e for e in items if any(t.name.strip().lower() == tlow for t in e.tags)]

        if filter_params.sort_by == EventSortBy.STARTS_AT_DESC:
            items.sort(key=lambda e: (e.starts_at, e.id), reverse=True)
        elif filter_params.sort_by == EventSortBy.CREATED_AT_DESC:
            items.sort(key=lambda e: (e.created_at, e.id), reverse=True)
        elif filter_params.sort_by == EventSortBy.REMAINING_SEATS_DESC:
            items.sort(key=lambda e: (-(e.capacity - e.registered_count), e.starts_at))
        else:
            items.sort(key=lambda e: (e.starts_at, e.id))

        total = len(items)
        return items[offset : offset + limit], total

    def get_event_with_details(self, event_id: int) -> EventRecord | None:
        return self.events.get(event_id)

    def get_event_for_update(self, event_id: int) -> EventRecord | None:
        return self.events.get(event_id)

    def get_user_participation(self, event_id: int, user_id: int) -> ParticipationRecord | None:
        return self.participations.get((event_id, user_id))

    def is_following_organizer(self, user_id: int, organizer_id: int) -> bool:
        return (user_id, organizer_id) in self.follows

    def existing_approved_tag_ids(self, tag_ids: list[int]) -> set[int]:
        return {tid for tid in tag_ids if tid in self.tags}

    def create_draft_event(
        self,
        *,
        owner_id: int,
        title: str,
        description: str,
        location: str,
        starts_at: datetime,
        ends_at: datetime,
        capacity: int,
        cutoff_at: datetime,
        image_url: str | None,
        tag_ids: list[int],
        created_at: datetime,
    ) -> EventRecord:
        eid = self._next_event_id
        self._next_event_id += 1
        rec = EventRecord(
            id=eid,
            owner_id=owner_id,
            title=title,
            description=description,
            location=location,
            starts_at=starts_at,
            ends_at=ends_at,
            capacity=capacity,
            cutoff_at=cutoff_at,
            image_url=image_url,
            status=EventStatus.DRAFT,
            version=1,
            cancellation_reason=None,
            cancelled_at=None,
            created_at=created_at,
            tags=[self.tags[tid] for tid in tag_ids],
        )
        self.events[eid] = rec
        return rec

    def update_event_direct(
        self,
        event_id: int,
        *,
        title: str,
        description: str,
        location: str,
        starts_at: datetime,
        ends_at: datetime,
        capacity: int,
        cutoff_at: datetime,
        image_url: str | None,
        tag_ids: list[int],
        new_version: int,
    ) -> EventRecord:
        old = self.events[event_id]
        updated = replace(
            old,
            title=title,
            description=description,
            location=location,
            starts_at=starts_at,
            ends_at=ends_at,
            capacity=capacity,
            cutoff_at=cutoff_at,
            image_url=image_url,
            tags=[self.tags[tid] for tid in tag_ids],
            version=new_version,
        )
        self.events[event_id] = updated
        return updated

    def has_open_revision(self, event_id: int) -> bool:
        return any(
            r.status in {ReviewStatus.PENDING_REVIEW, ReviewStatus.IN_REVIEW}
            for r in self.reviews.get(event_id, [])
        )

    def create_event_review(
        self,
        *,
        event_id: int,
        kind: ReviewKind,
        base_event_version: int,
        title: str,
        description: str,
        location: str,
        starts_at: datetime,
        ends_at: datetime,
        capacity: int,
        cutoff_at: datetime,
        image_url: str | None,
        tag_ids: list[int],
        submitted_at: datetime,
    ) -> ReviewRecord:
        rid = self._next_review_id
        self._next_review_id += 1
        rec = ReviewRecord(
            id=rid,
            event_id=event_id,
            kind=kind,
            status=ReviewStatus.PENDING_REVIEW,
        )
        self.reviews.setdefault(event_id, []).append(rec)
        return rec

    def mark_event_pending_approval(self, event_id: int, *, new_version: int) -> None:
        old = self.events[event_id]
        self.events[event_id] = replace(
            old, status=EventStatus.PENDING_APPROVAL, version=new_version
        )

    def delete_draft_event(self, event_id: int) -> None:
        self.events.pop(event_id, None)

    def list_owner_events(
        self, owner_id: int, status: EventStatus | None = None
    ) -> list[tuple[EventRecord, ReviewRecord | None]]:
        rows = [
            e
            for e in self.events.values()
            if e.owner_id == owner_id and (status is None or e.status == status)
        ]
        return [(e, (self.reviews.get(e.id) or [None])[-1]) for e in rows]

    def count_owner_events(self, owner_id: int) -> int:
        return sum(1 for e in self.events.values() if e.owner_id == owner_id)

    def commit(self) -> None:
        self.committed += 1


def _make_service() -> tuple[EventService, FakeEventRepository]:
    repo = FakeEventRepository()
    svc = EventService(repo, FakeIdentity(), FakeNotifications(), FixedClock(BASE_NOW))
    return svc, repo


def _sample_event(
    eid: int = 1,
    *,
    owner_id: int = 10,
    status: EventStatus = EventStatus.PUBLISHED,
    starts_at: datetime | None = None,
    capacity: int = 50,
    registered_count: int = 0,
    tags: list[TagRecord] | None = None,
    title: str = "Python Workshop",
) -> EventRecord:
    s = starts_at or (BASE_NOW + timedelta(days=5))
    return EventRecord(
        id=eid,
        owner_id=owner_id,
        title=title,
        description="Hands-on session",
        location="Room B101",
        starts_at=s,
        ends_at=s + timedelta(hours=2),
        capacity=capacity,
        cutoff_at=s - timedelta(hours=72),
        image_url=None,
        status=status,
        version=1,
        cancellation_reason=None,
        cancelled_at=None,
        created_at=BASE_NOW - timedelta(days=1),
        tags=tags or [TagRecord(1, "DRL", BASE_NOW)],
        registered_count=registered_count,
    )


def test_cutoff_validation_default_and_bounds() -> None:
    starts = BASE_NOW + timedelta(days=10)
    assert resolve_and_validate_cutoff(starts, None) == starts - timedelta(hours=72)
    assert resolve_and_validate_cutoff(starts, starts - timedelta(hours=24)) == (
        starts - timedelta(hours=24)
    )
    assert resolve_and_validate_cutoff(starts, starts - timedelta(hours=168)) == (
        starts - timedelta(hours=168)
    )
    with pytest.raises(EventValidationError):
        resolve_and_validate_cutoff(starts, starts - timedelta(hours=23))
    with pytest.raises(EventValidationError):
        resolve_and_validate_cutoff(starts, starts - timedelta(hours=169))


def test_discover_pagination_and_filters() -> None:
    svc, repo = _make_service()
    for i in range(1, 13):
        tags = [TagRecord(1, "DRL", BASE_NOW)]
        if i % 2 == 0:
            tags.append(TagRecord(3, "Technology", BASE_NOW))
        repo.add_event(
            _sample_event(
                i,
                title=f"Event {i}",
                starts_at=BASE_NOW + timedelta(days=5 + i),
                tags=tags,
            )
        )

    page1 = svc.discover(EventFilter(), page=1)
    assert page1.page_size == 10
    assert page1.total == 12
    assert page1.total_pages == 2
    assert len(page1.items) == 10

    # AND filter on multiple tag_ids
    filtered = svc.discover(EventFilter(tag_ids=[1, 3]), page=1)
    assert filtered.total == 6

    # Hashtag extraction (#DRL + keyword)
    hashtag = svc.discover(EventFilter(q="#DRL Event 2"), page=1)
    assert hashtag.total == 1
    assert hashtag.items[0].id == 2


def test_discover_rejects_inverted_date_range() -> None:
    with pytest.raises(ValueError, match="end_date"):
        EventFilter(start_date=date(2026, 12, 20), end_date=date(2026, 12, 10))


def test_details_allowed_actions_and_visibility() -> None:
    svc, repo = _make_service()
    event = repo.add_event(_sample_event(1, capacity=10, registered_count=2))
    student = FakePrincipal(user_id=99, student_id="24120001", organizer=False)

    # Guest: no allowed actions
    guest_detail = svc.details(event_id=event.id, principal=None)
    assert guest_detail.allowed_actions == []

    # Eligible student without participation -> register
    detail = svc.details(event_id=event.id, principal=student)
    assert detail.allowed_actions == ["register"]

    # PendingConfirmation -> withdraw_pending (even without student_id)
    repo.participations[(event.id, 99)] = ParticipationRecord(99, "PendingConfirmation", 1)
    no_mssv = FakePrincipal(user_id=99, student_id=None, organizer=False)
    assert svc.details(event_id=event.id, principal=no_mssv).allowed_actions == ["withdraw_pending"]

    # Registered before cutoff -> cancel
    repo.participations[(event.id, 99)] = ParticipationRecord(99, "Registered", 1)
    assert svc.details(event_id=event.id, principal=student).allowed_actions == ["cancel"]

    # Draft hidden from non-owner
    draft = repo.add_event(_sample_event(2, owner_id=10, status=EventStatus.DRAFT))
    with pytest.raises(EventNotFoundError):
        svc.details(event_id=draft.id, principal=student)


def test_create_edit_submit_delete_draft_and_published_revision() -> None:
    svc, repo = _make_service()
    org = FakePrincipal(user_id=10, organizer=True)
    starts = BASE_NOW + timedelta(days=10)

    created = svc.create_draft(
        org,
        EventCreate(
            title="AI Seminar",
            description="Intro to AI",
            location="Hall A",
            starts_at=starts,
            ends_at=starts + timedelta(hours=2),
            capacity=100,
            tag_ids=[1, 2],
        ),
    )
    assert created.status == EventStatus.DRAFT
    assert created.cutoff_at == starts - timedelta(hours=72)

    # Edit published event: stale version -> 409, no-op -> no revision, valid -> PublishedRevision
    pub = repo.add_event(_sample_event(50, owner_id=10, status=EventStatus.PUBLISHED))
    with pytest.raises(EventConflictError):
        svc.edit_event(
            org,
            pub.id,
            EventUpdate(
                expected_version=99,
                title="Changed",
                description=pub.description,
                location=pub.location,
                starts_at=pub.starts_at,
                ends_at=pub.ends_at,
                capacity=pub.capacity,
                cutoff_at=pub.cutoff_at,
                tag_ids=[1],
            ),
        )

    unchanged = svc.edit_event(
        org,
        pub.id,
        EventUpdate(
            expected_version=pub.version,
            title=pub.title,
            description=pub.description,
            location=pub.location,
            starts_at=pub.starts_at,
            ends_at=pub.ends_at,
            capacity=pub.capacity,
            cutoff_at=pub.cutoff_at,
            tag_ids=[1],
        ),
    )

    assert unchanged.outcome == "no_op"
    assert unchanged.review_id is None
    assert unchanged.version == pub.version
    assert not repo.reviews.get(pub.id)

    outcome = svc.edit_event(
        org,
        pub.id,
        EventUpdate(
            expected_version=pub.version,
            title="Updated Title",
            description=pub.description,
            location=pub.location,
            starts_at=pub.starts_at,
            ends_at=pub.ends_at,
            capacity=pub.capacity,
            cutoff_at=pub.cutoff_at,
            tag_ids=[1],
        ),
    )
    assert outcome.outcome == "revision_created"
    [review] = repo.reviews[pub.id]
    assert outcome.review_id == review.id
    assert review.kind == ReviewKind.PUBLISHED_REVISION

    # Second open revision rejected with 409
    with pytest.raises(EventConflictError):
        svc.edit_event(
            org,
            pub.id,
            EventUpdate(
                expected_version=pub.version,
                title="Another Title",
                description=pub.description,
                location=pub.location,
                starts_at=pub.starts_at,
                ends_at=pub.ends_at,
                capacity=pub.capacity,
                cutoff_at=pub.cutoff_at,
                tag_ids=[1],
            ),
        )


def test_my_events_former_organizer_read_only() -> None:
    svc, repo = _make_service()
    repo.add_event(_sample_event(1, owner_id=10, status=EventStatus.PUBLISHED))
    former = FakePrincipal(user_id=10, organizer=False)

    res = svc.my_events(former)
    assert res.is_read_only is True
    assert len(res.items) == 1

    # Non-organizer with zero history -> 403
    stranger = FakePrincipal(user_id=77, organizer=False)
    with pytest.raises(EventForbiddenError):
        svc.my_events(stranger)
