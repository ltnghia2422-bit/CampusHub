"""Business logic for public event discovery (F02) and organizer lifecycle (F03)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Protocol

from app.events.schemas import (
    EditOutcomeResponse,
    EventCardItem,
    EventCreate,
    EventDetailResponse,
    EventFilter,
    EventPageResponse,
    EventStatus,
    EventUpdate,
    LatestReviewSummary,
    MyEventItem,
    MyEventsResponse,
    MyParticipationSummary,
    ReviewAttemptResponse,
    ReviewKind,
    ReviewStatus,
    TagResponse,
)
from app.events.tags import ClockProtocol, PrincipalProtocol, TagRecord

FIXED_PAGE_SIZE = 10
DEFAULT_CUTOFF_OFFSET = timedelta(hours=72)
MIN_CUTOFF_OFFSET = timedelta(hours=24)
MAX_CUTOFF_OFFSET = timedelta(hours=168)
MIN_CANCEL_LEAD_TIME = timedelta(hours=24)


class EventError(Exception):
    """Base domain error for event operations."""

    def __init__(
        self, message: str, status_code: int = 400, code: str = "event_error"
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


class EventForbiddenError(EventError):
    """Raised when the caller lacks permission for an event operation."""

    def __init__(self, message: str = "Forbidden.") -> None:
        super().__init__(message, status_code=403, code="forbidden")


class EventNotFoundError(EventError):
    """Raised when an event does not exist or is not visible to the caller."""

    def __init__(self, message: str = "Event not found.") -> None:
        super().__init__(message, status_code=404, code="not_found")


class EventConflictError(EventError):
    """Raised on optimistic lock mismatch or invalid lifecycle transitions."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=409, code="conflict")


class EventValidationError(EventError):
    """Raised when business time/capacity/tag validation fails."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=422, code="validation_error")


@dataclass(frozen=True)
class EventRecord:
    """Repository-level projection of an event row."""

    id: int
    owner_id: int
    title: str
    description: str
    location: str
    starts_at: datetime
    ends_at: datetime
    capacity: int
    cutoff_at: datetime
    image_url: str | None
    status: EventStatus
    version: int
    cancellation_reason: str | None
    cancelled_at: datetime | None
    created_at: datetime
    tags: list[TagRecord]
    registered_count: int = 0


@dataclass(frozen=True)
class ReviewRecord:
    """Repository-level projection of an event_reviews row."""

    id: int
    event_id: int
    kind: ReviewKind
    status: ReviewStatus
    decision_note: str | None = None
    decided_at: datetime | None = None


@dataclass(frozen=True)
class ParticipationRecord:
    """Repository-level projection of a user's participation in an event."""

    user_id: int
    status: str
    cycle_no: int


class EventPrincipalProtocol(PrincipalProtocol, Protocol):
    """Authenticated caller identity with optional student ID and organizer flag."""

    student_id: str | None

    def can_organize(self) -> bool: ...


class EventIdentityServiceProtocol(Protocol):
    """Authorization contract delegated to auth/IdentityService."""

    def require_organizer(self, principal: EventPrincipalProtocol) -> None: ...

    def require_owner(self, principal: EventPrincipalProtocol, owner_id: int) -> None: ...


class NotificationServiceProtocol(Protocol):
    """Transactional notification contract (PA3 ADR-002; must not self-commit)."""

    def record_outcome(
        self,
        *,
        idempotency_key: str,
        recipient_user_ids: list[int],
        kind: str,
        event_id: int,
        message: str,
    ) -> None: ...


class EventRepositoryProtocol(Protocol):
    """Persistence contract for events, event_tags, event_reviews, and read joins."""

    def discover_published(
        self,
        *,
        filter_params: EventFilter,
        now: datetime,
        limit: int,
        offset: int,
    ) -> tuple[list[EventRecord], int]: ...

    def get_event_with_details(self, event_id: int) -> EventRecord | None: ...

    def get_event_for_update(self, event_id: int) -> EventRecord | None: ...

    def get_user_participation(
        self, event_id: int, user_id: int
    ) -> ParticipationRecord | None: ...

    def is_following_organizer(self, user_id: int, organizer_id: int) -> bool: ...

    def existing_approved_tag_ids(self, tag_ids: list[int]) -> set[int]: ...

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
    ) -> EventRecord: ...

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
    ) -> EventRecord: ...

    def has_open_revision(self, event_id: int) -> bool: ...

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
    ) -> ReviewRecord: ...

    def mark_event_pending_approval(
        self, event_id: int, *, new_version: int
    ) -> None: ...

    def cancel_event_atomic(
        self,
        event_id: int,
        *,
        reason: str,
        cancelled_at: datetime,
        new_version: int,
    ) -> tuple[EventRecord, list[int]]:
        """Update event to Cancelled, invalidate open revisions, transition
        Registered/PendingConfirmation participations to CancelledByOrganizer,
        and return (updated_event, affected_user_ids) within the active transaction.
        """
        ...

    def delete_draft_event(self, event_id: int) -> None: ...

    def list_owner_events(
        self, owner_id: int, status: EventStatus | None = None
    ) -> list[tuple[EventRecord, ReviewRecord | None]]: ...

    def count_owner_events(self, owner_id: int) -> int: ...

    def commit(self) -> None: ...


def resolve_and_validate_cutoff(
    starts_at: datetime, cutoff_at: datetime | None
) -> datetime:
    """Resolve default cutoff (S - 72h) and enforce 24h <= (S - C) <= 168h."""
    resolved = cutoff_at if cutoff_at is not None else starts_at - DEFAULT_CUTOFF_OFFSET
    lead_time = starts_at - resolved
    if lead_time < MIN_CUTOFF_OFFSET or lead_time > MAX_CUTOFF_OFFSET:
        raise EventValidationError(
            "cutoff_at must be between 24 and 168 hours before starts_at."
        )
    return resolved


class EventService:
    """Core business logic for F02 (Discovery) and F03 (Event Management)."""

    def __init__(
        self,
        repository: EventRepositoryProtocol,
        identity: EventIdentityServiceProtocol,
        notifications: NotificationServiceProtocol,
        clock: ClockProtocol,
    ) -> None:
        self._repo = repository
        self._identity = identity
        self._notifications = notifications
        self._clock = clock

    def discover(
        self, filter_params: EventFilter, page: int = 1
    ) -> EventPageResponse:
        """Return paginated Published events (fixed 10/page, AND filters)."""
        if page < 1:
            raise EventValidationError("page must be greater than or equal to 1.")

        now = self._clock.now()
        offset = (page - 1) * FIXED_PAGE_SIZE
        records, total = self._repo.discover_published(
            filter_params=filter_params,
            now=now,
            limit=FIXED_PAGE_SIZE,
            offset=offset,
        )
        total_pages = math.ceil(total / FIXED_PAGE_SIZE) if total > 0 else 0
        items = [self._to_card_item(record) for record in records]
        return EventPageResponse(
            items=items,
            total=total,
            page=page,
            page_size=FIXED_PAGE_SIZE,
            total_pages=total_pages,
        )

    def details(
        self, principal: EventPrincipalProtocol | None, event_id: int
    ) -> EventDetailResponse:
        """Return public event details, enforcing visibility rules for non-Published."""
        event = self._repo.get_event_with_details(event_id)
        if event is None:
            raise EventNotFoundError()

        participation: ParticipationRecord | None = None
        if principal is not None:
            participation = self._repo.get_user_participation(
                event_id, principal.user_id
            )

        if event.status == EventStatus.PUBLISHED:
            pass
        elif event.status == EventStatus.CANCELLED:
            if principal is None or participation is None:
                raise EventNotFoundError()
        else:
            raise EventNotFoundError()

        is_following = False
        if principal is not None and principal.student_id is not None:
            is_following = self._repo.is_following_organizer(
                principal.user_id, event.owner_id
            )

        my_participation = (
            MyParticipationSummary(
                status=participation.status, cycle_no=participation.cycle_no
            )
            if participation is not None
            else None
        )
        allowed_actions = self._compute_allowed_actions(
            principal=principal,
            event=event,
            participation=participation,
        )
        return self._to_detail_response(
            event,
            my_participation=my_participation,
            is_following_organizer=is_following,
            allowed_actions=allowed_actions,
        )

    def _compute_allowed_actions(
        self,
        *,
        principal: EventPrincipalProtocol | None,
        event: EventRecord,
        participation: ParticipationRecord | None,
    ) -> list[str]:
        """Compute permitted registration actions for SCR-04 based on current state."""
        if principal is None or event.status != EventStatus.PUBLISHED:
            return []

        now = self._clock.now()
        if participation is None or participation.status in (
            "CancelledByUser",
            "RejectedFull",
        ):
            if now < event.cutoff_at and event.registered_count < event.capacity:
                return ["register"]
            return []

        if participation.status == "PendingConfirmation":
            return ["withdraw_pending"]

        if participation.status == "Registered":
            if now < event.cutoff_at:
                return ["cancel"]
            return []

        return []

    def create_draft(
        self, principal: EventPrincipalProtocol, data: EventCreate
    ) -> EventDetailResponse:
        """Create a new event in Draft status (version=1)."""
        self._identity.require_organizer(principal)
        now = self._clock.now()

        if data.starts_at <= now:
            raise EventValidationError("starts_at must be in the future.")

        cutoff_at = resolve_and_validate_cutoff(data.starts_at, data.cutoff_at)
        self._ensure_approved_tags(data.tag_ids)

        created = self._repo.create_draft_event(
            owner_id=principal.user_id,
            title=data.title,
            description=data.description,
            location=data.location,
            starts_at=data.starts_at,
            ends_at=data.ends_at,
            capacity=data.capacity,
            cutoff_at=cutoff_at,
            image_url=str(data.image_url) if data.image_url is not None else None,
            tag_ids=data.tag_ids,
            created_at=now,
        )
        self._repo.commit()
        return self._to_detail_response(created)

    def edit_event(
        self,
        principal: EventPrincipalProtocol,
        event_id: int,
        data: EventUpdate,
    ) -> EditOutcomeResponse:
        """Edit Draft/Rejected directly or create a PublishedRevision for Published."""
        self._identity.require_organizer(principal)
        now = self._clock.now()

        event = self._repo.get_event_for_update(event_id)
        if event is None:
            raise EventNotFoundError()

        self._identity.require_owner(principal, event.owner_id)

        if event.version != data.expected_version:
            raise EventConflictError(
                "Event version mismatch. Please refresh and try again."
            )

        if event.status in (EventStatus.PENDING_APPROVAL, EventStatus.CANCELLED):
            raise EventConflictError(
                f"Cannot edit an event in {event.status.value} status."
            )

        if data.starts_at <= now:
            raise EventValidationError("starts_at must be in the future.")

        cutoff_at = resolve_and_validate_cutoff(data.starts_at, data.cutoff_at)
        if data.capacity < event.registered_count:
            raise EventValidationError(
                "capacity cannot be less than current registered_count."
            )

        self._ensure_approved_tags(data.tag_ids)
        image_url_str = str(data.image_url) if data.image_url is not None else None

        if event.status in (EventStatus.DRAFT, EventStatus.REJECTED):
            updated = self._repo.update_event_direct(
                event_id,
                title=data.title,
                description=data.description,
                location=data.location,
                starts_at=data.starts_at,
                ends_at=data.ends_at,
                capacity=data.capacity,
                cutoff_at=cutoff_at,
                image_url=image_url_str,
                tag_ids=data.tag_ids,
                new_version=event.version + 1,
            )
            self._repo.commit()
            return EditOutcomeResponse(
                outcome="updated",
                event_id=updated.id,
                version=updated.version,
                review_id=None,
            )

        # Published event: no-op check, then create PublishedRevision without mutating event.
        if self._is_identical_content(event, data, cutoff_at, image_url_str):
            return EditOutcomeResponse(
                outcome="no_op",
                event_id=event.id,
                version=event.version,
                review_id=None,
            )

        if self._repo.has_open_revision(event.id):
            raise EventConflictError(
                "An open revision already exists for this published event."
            )

        if now >= event.cutoff_at or now >= cutoff_at:
            raise EventValidationError(
                "Published events can only be revised before the registration cutoff."
            )

        review = self._repo.create_event_review(
            event_id=event.id,
            kind=ReviewKind.PUBLISHED_REVISION,
            base_event_version=event.version,
            title=data.title,
            description=data.description,
            location=data.location,
            starts_at=data.starts_at,
            ends_at=data.ends_at,
            capacity=data.capacity,
            cutoff_at=cutoff_at,
            image_url=image_url_str,
            tag_ids=data.tag_ids,
            submitted_at=now,
        )
        self._repo.commit()
        return EditOutcomeResponse(
            outcome="revision_created",
            event_id=event.id,
            version=event.version,
            review_id=review.id,
        )

    def submit_event(
        self,
        principal: EventPrincipalProtocol,
        event_id: int,
        expected_version: int,
    ) -> ReviewAttemptResponse:
        """Submit a Draft or Rejected event for initial admin approval."""
        self._identity.require_organizer(principal)
        now = self._clock.now()

        event = self._repo.get_event_for_update(event_id)
        if event is None:
            raise EventNotFoundError()

        self._identity.require_owner(principal, event.owner_id)

        if event.version != expected_version:
            raise EventConflictError(
                "Event version mismatch. Please refresh and try again."
            )

        if event.status not in (EventStatus.DRAFT, EventStatus.REJECTED):
            raise EventConflictError(
                "Only Draft or Rejected events can be submitted for approval."
            )

        if now >= event.cutoff_at:
            raise EventValidationError(
                "Cannot submit event after its registration cutoff time."
            )

        new_version = event.version + 1
        self._repo.mark_event_pending_approval(event.id, new_version=new_version)
        review = self._repo.create_event_review(
            event_id=event.id,
            kind=ReviewKind.INITIAL_SUBMISSION,
            base_event_version=new_version,
            title=event.title,
            description=event.description,
            location=event.location,
            starts_at=event.starts_at,
            ends_at=event.ends_at,
            capacity=event.capacity,
            cutoff_at=event.cutoff_at,
            image_url=event.image_url,
            tag_ids=[tag.id for tag in event.tags],
            submitted_at=now,
        )
        self._repo.commit()
        return ReviewAttemptResponse(
            review_id=review.id,
            event_id=event.id,
            kind=review.kind,
            status=review.status,
            event_version=new_version,
        )

    def cancel_event(
        self,
        principal: EventPrincipalProtocol,
        event_id: int,
        reason: str,
    ) -> EventDetailResponse:
        """Cancel a Published event atomically if t <= S - 24h (idempotent)."""
        self._identity.require_organizer(principal)
        cleaned_reason = reason.strip()
        if not cleaned_reason:
            raise EventValidationError("Cancellation reason must not be blank.")

        now = self._clock.now()
        event = self._repo.get_event_for_update(event_id)
        if event is None:
            raise EventNotFoundError()

        self._identity.require_owner(principal, event.owner_id)

        # Idempotent retry: already cancelled -> return current state without re-sending N4.
        if event.status == EventStatus.CANCELLED:
            return self._to_detail_response(event)

        if event.status != EventStatus.PUBLISHED:
            raise EventConflictError("Only Published events can be cancelled.")

        if now > event.starts_at - MIN_CANCEL_LEAD_TIME:
            raise EventValidationError(
                "Published events can only be cancelled at least 24 hours before starts_at."
            )

        cancelled_event, affected_user_ids = self._repo.cancel_event_atomic(
            event.id,
            reason=cleaned_reason,
            cancelled_at=now,
            new_version=event.version + 1,
        )
        if affected_user_ids:
            self._notifications.record_outcome(
                idempotency_key=f"event_cancel:{event.id}",
                recipient_user_ids=affected_user_ids,
                kind="N4",
                event_id=event.id,
                message=f"Event '{event.title}' has been cancelled: {cleaned_reason}",
            )
        self._repo.commit()
        return self._to_detail_response(cancelled_event)

    def delete_draft(
        self, principal: EventPrincipalProtocol, event_id: int
    ) -> None:
        """Permanently delete an event only when its status is Draft."""
        self._identity.require_organizer(principal)
        event = self._repo.get_event_for_update(event_id)
        if event is None:
            raise EventNotFoundError()

        self._identity.require_owner(principal, event.owner_id)

        if event.status != EventStatus.DRAFT:
            raise EventConflictError("Only Draft events can be deleted.")

        self._repo.delete_draft_event(event.id)
        self._repo.commit()

    def my_events(
        self,
        principal: EventPrincipalProtocol,
        status: EventStatus | None = None,
    ) -> MyEventsResponse:
        """Return organizer-owned events (supports read-only mode for former organizers)."""
        can_manage = principal.can_organize()
        if not can_manage and self._repo.count_owner_events(principal.user_id) == 0:
            raise EventForbiddenError(
                "You do not have organizer permissions or any owned events."
            )

        rows = self._repo.list_owner_events(principal.user_id, status=status)
        items = [
            MyEventItem(
                id=event.id,
                title=event.title,
                location=event.location,
                starts_at=event.starts_at,
                ends_at=event.ends_at,
                capacity=event.capacity,
                registered_count=event.registered_count,
                cutoff_at=event.cutoff_at,
                status=event.status,
                version=event.version,
                cancellation_reason=event.cancellation_reason,
                latest_review=(
                    LatestReviewSummary(
                        id=review.id,
                        kind=review.kind,
                        status=review.status,
                        decision_note=review.decision_note,
                        decided_at=review.decided_at,
                    )
                    if review is not None
                    else None
                ),
                can_manage=can_manage,
            )
            for event, review in rows
        ]
        return MyEventsResponse(items=items, is_read_only=not can_manage)

    def _ensure_approved_tags(self, tag_ids: list[int]) -> None:
        if not tag_ids:
            return
        existing = self._repo.existing_approved_tag_ids(tag_ids)
        missing = [tag_id for tag_id in tag_ids if tag_id not in existing]
        if missing:
            raise EventValidationError(
                f"Unknown or unapproved tag_ids: {missing}."
            )

    @staticmethod
    def _is_identical_content(
        event: EventRecord,
        data: EventUpdate,
        cutoff_at: datetime,
        image_url_str: str | None,
    ) -> bool:
        current_tag_ids = {tag.id for tag in event.tags}
        return (
            event.title == data.title
            and event.description == data.description
            and event.location == data.location
            and event.starts_at == data.starts_at
            and event.ends_at == data.ends_at
            and event.capacity == data.capacity
            and event.cutoff_at == cutoff_at
            and event.image_url == image_url_str
            and current_tag_ids == set(data.tag_ids)
        )

    @staticmethod
    def _to_card_item(record: EventRecord) -> EventCardItem:
        remaining = max(0, record.capacity - record.registered_count)
        return EventCardItem(
            id=record.id,
            owner_id=record.owner_id,
            title=record.title,
            location=record.location,
            starts_at=record.starts_at,
            ends_at=record.ends_at,
            capacity=record.capacity,
            registered_count=record.registered_count,
            remaining_seats=remaining,
            cutoff_at=record.cutoff_at,
            image_url=record.image_url,
            status=record.status,
            tags=[TagResponse.model_validate(tag) for tag in record.tags],
        )

    @staticmethod
    def _to_detail_response(
        record: EventRecord,
        *,
        my_participation: MyParticipationSummary | None = None,
        is_following_organizer: bool = False,
        allowed_actions: list[str] | None = None,
    ) -> EventDetailResponse:
        remaining = max(0, record.capacity - record.registered_count)
        return EventDetailResponse(
            id=record.id,
            owner_id=record.owner_id,
            title=record.title,
            description=record.description,
            location=record.location,
            starts_at=record.starts_at,
            ends_at=record.ends_at,
            capacity=record.capacity,
            registered_count=record.registered_count,
            remaining_seats=remaining,
            cutoff_at=record.cutoff_at,
            image_url=record.image_url,
            status=record.status,
            version=record.version,
            cancellation_reason=record.cancellation_reason,
            cancelled_at=record.cancelled_at,
            created_at=record.created_at,
            tags=[TagResponse.model_validate(tag) for tag in record.tags],
            my_participation=my_participation,
            is_following_organizer=is_following_organizer,
            allowed_actions=allowed_actions or [],
        )
