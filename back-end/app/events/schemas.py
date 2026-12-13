"""Pydantic v2 request and response schemas for the Events module (F02, F03, FR-52)."""

from __future__ import annotations

from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator


class EventStatus(StrEnum):
    """Lifecycle states of an event (PA3 §5.2)."""

    DRAFT = "Draft"
    PENDING_APPROVAL = "PendingApproval"
    REJECTED = "Rejected"
    PUBLISHED = "Published"
    CANCELLED = "Cancelled"


class ReviewKind(StrEnum):
    """Types of event review submissions."""

    INITIAL_SUBMISSION = "InitialSubmission"
    PUBLISHED_REVISION = "PublishedRevision"


class ReviewStatus(StrEnum):
    """Lifecycle states of an event review record."""

    PENDING_REVIEW = "PendingReview"
    IN_REVIEW = "InReview"
    APPROVED = "Approved"
    REJECTED = "Rejected"


class TagRequestStatus(StrEnum):
    """Lifecycle states of an organizer tag proposal (FR-52)."""

    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"


class EventSortBy(StrEnum):
    """Supported sort orders for public event discovery."""

    STARTS_AT_ASC = "starts_at_asc"
    STARTS_AT_DESC = "starts_at_desc"
    CREATED_AT_DESC = "created_at_desc"
    REMAINING_SEATS_DESC = "remaining_seats_desc"


class TagSortBy(StrEnum):
    """Supported sort orders for the approved tag catalog."""

    NAME_ASC = "name_asc"
    NAME_DESC = "name_desc"
    CREATED_AT_DESC = "created_at_desc"


class TagCreate(BaseModel):
    """Request body for POST /api/admin/tags (admin direct tag creation)."""

    name: str = Field(..., min_length=1, max_length=64)

    @field_validator("name")
    @classmethod
    def validate_non_blank_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Tag name must not be blank.")
        return cleaned


class TagUpdate(BaseModel):
    """Request body for PUT /api/admin/tags/{tag_id} (admin tag rename)."""

    name: str = Field(..., min_length=1, max_length=64)

    @field_validator("name")
    @classmethod
    def validate_non_blank_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Tag name must not be blank.")
        return cleaned


class TagResponse(BaseModel):
    """Approved tag returned by GET /api/tags and embedded in event responses."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    created_at: datetime


class TagRequestCreate(BaseModel):
    """Request body for POST /api/organizer/tag-requests."""

    proposed_name: str = Field(..., min_length=1, max_length=64)

    @field_validator("proposed_name")
    @classmethod
    def validate_non_blank_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Tag name must not be blank.")
        return cleaned


class TagDecisionRequest(BaseModel):
    """Request body for POST /api/admin/tag-requests/{request_id}/decision."""

    approve: bool
    decision_note: str = Field(..., min_length=1, max_length=500)

    @field_validator("decision_note")
    @classmethod
    def validate_non_blank_note(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Decision note must not be blank.")
        return cleaned


class TagRequestResponse(BaseModel):
    """Tag proposal details returned to organizers and admins."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    proposer_id: int
    proposed_name: str
    status: TagRequestStatus
    submitted_at: datetime
    decided_by: int | None = None
    decision_note: str | None = None
    decided_at: datetime | None = None
    approved_tag_id: int | None = None


class EventFilter(BaseModel):
    """Query filter for public event discovery (GET /api/events)."""

    q: str | None = Field(default=None, max_length=200)
    start_date: date | None = None
    end_date: date | None = None
    organizer_id: int | None = Field(default=None, gt=0)
    available: bool | None = None
    tag_ids: list[int] = Field(default_factory=list)
    tag_names: list[str] = Field(default_factory=list)
    sort_by: EventSortBy = EventSortBy.STARTS_AT_ASC

    @field_validator("q")
    @classmethod
    def normalize_query(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned if cleaned else None

    @model_validator(mode="after")
    def extract_hashtag_filters(self) -> EventFilter:
        """Extract #tag tokens from q into tag_names while keeping remaining text in q."""
        if self.q:
            text_tokens: list[str] = []
            extracted_tags: list[str] = list(self.tag_names)
            for token in self.q.split():
                if token.startswith("#") and len(token) > 1:
                    tag_name = token[1:].strip().lower()
                    if tag_name and tag_name not in extracted_tags:
                        extracted_tags.append(tag_name)
                else:
                    text_tokens.append(token)
            self.tag_names = extracted_tags
            self.q = " ".join(text_tokens) if text_tokens else None
        return self

    @model_validator(mode="after")
    def validate_date_range(self) -> EventFilter:
        if (
            self.start_date is not None
            and self.end_date is not None
            and self.start_date > self.end_date
        ):
            raise ValueError("start_date must be less than or equal to end_date.")
        return self


class EventBase(BaseModel):
    """Shared editable fields for creating and updating events."""

    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1, max_length=5000)
    location: str = Field(..., min_length=1, max_length=300)
    starts_at: datetime
    ends_at: datetime
    capacity: int = Field(..., gt=0)
    cutoff_at: datetime | None = None
    image_url: HttpUrl | None = None
    tag_ids: list[int] = Field(default_factory=list)

    @field_validator("title", "description", "location")
    @classmethod
    def validate_non_blank_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field must not be blank.")
        return cleaned

    @field_validator("tag_ids")
    @classmethod
    def deduplicate_tag_ids(cls, value: list[int]) -> list[int]:
        if any(tag_id <= 0 for tag_id in value):
            raise ValueError("All tag_ids must be positive integers.")
        return list(dict.fromkeys(value))

    @model_validator(mode="after")
    def validate_time_bounds(self) -> EventBase:
        if self.ends_at <= self.starts_at:
            raise ValueError("ends_at must be strictly after starts_at.")
        return self


class EventCreate(EventBase):
    """Request body for POST /api/organizer/events."""


class EventUpdate(EventBase):
    """Request body for PUT /api/organizer/events/{event_id}."""

    expected_version: int = Field(..., ge=1)


class EventSubmitRequest(BaseModel):
    """Request body for POST /api/organizer/events/{event_id}/submit."""

    expected_version: int = Field(..., ge=1)


class EventCancelRequest(BaseModel):
    """Request body for POST /api/organizer/events/{event_id}/cancel."""

    reason: str = Field(..., min_length=1, max_length=1000)

    @field_validator("reason")
    @classmethod
    def validate_non_blank_reason(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Cancellation reason must not be blank.")
        return cleaned


class MyParticipationSummary(BaseModel):
    """Current user's participation status attached to event detail responses."""

    status: str
    cycle_no: int


class LatestReviewSummary(BaseModel):
    """Latest review metadata attached to organizer event listings."""

    id: int
    kind: ReviewKind
    status: ReviewStatus
    decision_note: str | None = None
    decided_at: datetime | None = None


class EventCardItem(BaseModel):
    """Event card DTO for SCR-03 public discovery list."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    title: str
    location: str
    starts_at: datetime
    ends_at: datetime
    capacity: int
    registered_count: int
    remaining_seats: int
    cutoff_at: datetime
    image_url: str | None = None
    status: EventStatus
    tags: list[TagResponse] = Field(default_factory=list)


class EventPageResponse(BaseModel):
    """Paginated response for GET /api/events (fixed page_size=10)."""

    items: list[EventCardItem]
    total: int = Field(..., ge=0)
    page: int = Field(..., ge=1)
    page_size: int = Field(default=10, ge=10, le=10)
    total_pages: int = Field(..., ge=0)


class EventDetailResponse(BaseModel):
    """Detailed event DTO for GET /api/events/{event_id} (SCR-04)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_id: int
    title: str
    description: str
    location: str
    starts_at: datetime
    ends_at: datetime
    capacity: int
    registered_count: int
    remaining_seats: int
    cutoff_at: datetime
    image_url: str | None = None
    status: EventStatus
    version: int
    cancellation_reason: str | None = None
    cancelled_at: datetime | None = None
    created_at: datetime
    tags: list[TagResponse] = Field(default_factory=list)
    my_participation: MyParticipationSummary | None = None
    is_following_organizer: bool = False
    allowed_actions: list[str] = Field(default_factory=list)


class MyEventItem(BaseModel):
    """Organizer-owned event DTO for GET /api/organizer/events (SCR-08)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    location: str
    starts_at: datetime
    ends_at: datetime
    capacity: int
    registered_count: int
    cutoff_at: datetime
    status: EventStatus
    version: int
    cancellation_reason: str | None = None
    latest_review: LatestReviewSummary | None = None
    can_manage: bool


class MyEventsResponse(BaseModel):
    """Response wrapper for GET /api/organizer/events."""

    items: list[MyEventItem]
    is_read_only: bool


class EditOutcomeResponse(BaseModel):
    """Response for PUT /api/organizer/events/{event_id}."""

    outcome: str = Field(..., description="One of: updated, revision_created, no_op")
    event_id: int
    version: int
    review_id: int | None = None


class ReviewAttemptResponse(BaseModel):
    """Response for POST /api/organizer/events/{event_id}/submit."""

    review_id: int
    event_id: int
    kind: ReviewKind
    status: ReviewStatus
    event_version: int
