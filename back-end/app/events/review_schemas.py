"""Pydantic request/response schemas for F07 admin event reviews (JSON is camelCase)."""

from datetime import datetime
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    PositiveInt,
    StrictBool,
    StrictStr,
)
from pydantic.alias_generators import to_camel

from app.core.clock import APP_TIMEZONE
from app.models.events import EventStatus, ReviewKind, ReviewStatus


def _trimmed_note(value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Decision note must not be blank.")
    return cleaned


def _local(dt: datetime) -> datetime:
    return dt.astimezone(APP_TIMEZONE)


def _local_opt(dt: datetime | None) -> datetime | None:
    return None if dt is None else dt.astimezone(APP_TIMEZONE)


class ReviewSchema(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        extra="forbid",
        from_attributes=True,
    )


class TagSummary(ReviewSchema):
    id: int
    name: str


class EventSnapshot(ReviewSchema):
    title: str
    description: str
    location: str
    starts_at: datetime
    ends_at: datetime
    capacity: int
    cutoff_at: datetime
    image_url: str | None
    tags: list[TagSummary]

    @classmethod
    def of(
        cls,
        *,
        title: str,
        description: str,
        location: str,
        starts_at: datetime,
        ends_at: datetime,
        capacity: int,
        cutoff_at: datetime,
        image_url: str | None,
        tags: list[TagSummary],
    ) -> "EventSnapshot":
        return cls(
            title=title,
            description=description,
            location=location,
            starts_at=_local(starts_at),
            ends_at=_local(ends_at),
            capacity=capacity,
            cutoff_at=_local(cutoff_at),
            image_url=image_url,
            tags=tags,
        )


class ReviewHistoryItem(ReviewSchema):
    id: int
    kind: ReviewKind
    status: ReviewStatus
    submitted_at: datetime
    reviewer_id: int | None
    reviewer_name: str | None
    decision_note: str | None
    decided_at: datetime | None
    invalidated_at: datetime | None

    @classmethod
    def of(
        cls,
        *,
        review_id: int,
        kind: ReviewKind,
        status: ReviewStatus,
        submitted_at: datetime,
        reviewer_id: int | None,
        reviewer_name: str | None,
        decision_note: str | None,
        decided_at: datetime | None,
        invalidated_at: datetime | None,
    ) -> "ReviewHistoryItem":
        return cls(
            id=review_id,
            kind=kind,
            status=status,
            submitted_at=_local(submitted_at),
            reviewer_id=reviewer_id,
            reviewer_name=reviewer_name,
            decision_note=decision_note,
            decided_at=_local_opt(decided_at),
            invalidated_at=_local_opt(invalidated_at),
        )


class ReviewQueueItem(ReviewSchema):
    id: int
    event_id: int
    kind: ReviewKind
    status: ReviewStatus
    version: int
    base_event_version: int
    proposed_title: str
    event_status: EventStatus
    owner_id: int
    owner_name: str
    owner_email: str
    submitted_at: datetime
    invalidated_at: datetime | None

    @classmethod
    def of(
        cls,
        *,
        review_id: int,
        event_id: int,
        kind: ReviewKind,
        status: ReviewStatus,
        version: int,
        base_event_version: int,
        proposed_title: str,
        event_status: EventStatus,
        owner_id: int,
        owner_name: str,
        owner_email: str,
        submitted_at: datetime,
        invalidated_at: datetime | None,
    ) -> "ReviewQueueItem":
        return cls(
            id=review_id,
            event_id=event_id,
            kind=kind,
            status=status,
            version=version,
            base_event_version=base_event_version,
            proposed_title=proposed_title,
            event_status=event_status,
            owner_id=owner_id,
            owner_name=owner_name,
            owner_email=owner_email,
            submitted_at=_local(submitted_at),
            invalidated_at=_local_opt(invalidated_at),
        )


class ReviewQueueResponse(ReviewSchema):
    items: list[ReviewQueueItem]
    page: int
    page_size: int
    total: int


class ReviewDetailResponse(ReviewSchema):
    id: int
    event_id: int
    kind: ReviewKind
    status: ReviewStatus
    version: int
    base_event_version: int
    event_status: EventStatus
    owner_id: int
    owner_name: str
    owner_email: str
    submitted_at: datetime
    reviewer_id: int | None
    decision_note: str | None
    decided_at: datetime | None
    invalidated_at: datetime | None
    current_event: EventSnapshot
    proposed_event: EventSnapshot
    history: list[ReviewHistoryItem]

    @classmethod
    def of(
        cls,
        *,
        review_id: int,
        event_id: int,
        kind: ReviewKind,
        status: ReviewStatus,
        version: int,
        base_event_version: int,
        event_status: EventStatus,
        owner_id: int,
        owner_name: str,
        owner_email: str,
        submitted_at: datetime,
        reviewer_id: int | None,
        decision_note: str | None,
        decided_at: datetime | None,
        invalidated_at: datetime | None,
        current_event: EventSnapshot,
        proposed_event: EventSnapshot,
        history: list[ReviewHistoryItem],
    ) -> "ReviewDetailResponse":
        return cls(
            id=review_id,
            event_id=event_id,
            kind=kind,
            status=status,
            version=version,
            base_event_version=base_event_version,
            event_status=event_status,
            owner_id=owner_id,
            owner_name=owner_name,
            owner_email=owner_email,
            submitted_at=_local(submitted_at),
            reviewer_id=reviewer_id,
            decision_note=decision_note,
            decided_at=_local_opt(decided_at),
            invalidated_at=_local_opt(invalidated_at),
            current_event=current_event,
            proposed_event=proposed_event,
            history=history,
        )


class ReviewDecisionRequest(ReviewSchema):
    expected_version: PositiveInt = Field(strict=True)
    approve: StrictBool
    note: Annotated[StrictStr, AfterValidator(_trimmed_note)]


class ReviewDecisionResponse(ReviewSchema):
    review_id: int
    event_id: int
    kind: ReviewKind
    review_status: ReviewStatus
    review_version: int
    event_status: EventStatus
    event_version: int
    decision_note: str
    decided_at: datetime

    @classmethod
    def of(
        cls,
        *,
        review_id: int,
        event_id: int,
        kind: ReviewKind,
        review_status: ReviewStatus,
        review_version: int,
        event_status: EventStatus,
        event_version: int,
        decision_note: str,
        decided_at: datetime,
    ) -> "ReviewDecisionResponse":
        return cls(
            review_id=review_id,
            event_id=event_id,
            kind=kind,
            review_status=review_status,
            review_version=review_version,
            event_status=event_status,
            event_version=event_version,
            decision_note=decision_note,
            decided_at=_local(decided_at),
        )
