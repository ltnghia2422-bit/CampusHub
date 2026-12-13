"""Tag, event and review tables (PA3 §5.2.7-5.2.12, indexes §5.3.2)."""

from datetime import datetime
from enum import StrEnum

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, Identity, Index, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base
from app.models.constraints import final_decision, nonblank, nonblank_if_present, one_of
from app.models.identity import RequestStatus


class EventStatus(StrEnum):
    DRAFT = "Draft"
    PENDING_APPROVAL = "PendingApproval"
    REJECTED = "Rejected"
    PUBLISHED = "Published"
    CANCELLED = "Cancelled"


class ReviewStatus(StrEnum):
    PENDING_REVIEW = "PendingReview"
    IN_REVIEW = "InReview"
    APPROVED = "Approved"
    REJECTED = "Rejected"


class ReviewKind(StrEnum):
    INITIAL_SUBMISSION = "InitialSubmission"
    PUBLISHED_REVISION = "PublishedRevision"


_OPEN_REVIEW = "'PendingReview', 'InReview'"
_OPEN_REVIEW_ROW = f"status IN ({_OPEN_REVIEW}) AND invalidated_at IS NULL"


def _cutoff_window(start: str, cutoff: str) -> str:
    """Cutoff C is 24 to 168 elapsed hours before start S, both ends included."""
    return f"{cutoff} BETWEEN {start} - INTERVAL '168 hours' AND {start} - INTERVAL '24 hours'"


class Tag(Base):
    __tablename__ = "tags"
    __table_args__ = (
        CheckConstraint(nonblank("name"), name="name_nonblank"),
        Index("uq_tags_normalized_name", text("lower(btrim(name))"), unique=True),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    name: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class TagRequest(Base):
    __tablename__ = "tag_requests"
    __table_args__ = (
        CheckConstraint(nonblank("proposed_name"), name="proposed_name_nonblank"),
        CheckConstraint(one_of("status", RequestStatus), name="status"),
        CheckConstraint(final_decision("'Pending'", "decided_by"), name="decision_complete"),
        CheckConstraint(
            "approved_tag_id IS NULL OR status = 'Approved'", name="approved_tag_only_if_approved"
        ),
        # §5.2.8: duplicate pending proposals from the same account are prevented.
        # Supplementary index: it is not listed in PA3 §5.3.2 (decision recorded for CH-007b).
        Index(
            "uq_tag_requests_pending",
            "proposer_id",
            text("lower(btrim(proposed_name))"),
            unique=True,
            postgresql_where=text("status = 'Pending'"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    proposer_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    proposed_name: Mapped[str]
    status: Mapped[str] = mapped_column(server_default=RequestStatus.PENDING)
    submitted_at: Mapped[datetime] = mapped_column(server_default=func.now())
    decided_by: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"))
    decision_note: Mapped[str | None]
    decided_at: Mapped[datetime | None]
    approved_tag_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("tags.id"), unique=True
    )


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
        CheckConstraint(nonblank("title"), name="title_nonblank"),
        CheckConstraint(nonblank("description"), name="description_nonblank"),
        CheckConstraint(nonblank("location"), name="location_nonblank"),
        CheckConstraint("capacity > 0", name="capacity_positive"),
        CheckConstraint(nonblank_if_present("image_url"), name="image_url_nonblank"),
        CheckConstraint(one_of("status", EventStatus), name="status"),
        CheckConstraint("version >= 1", name="version_positive"),
        CheckConstraint("ends_at > starts_at", name="ends_after_start"),
        CheckConstraint(_cutoff_window("starts_at", "cutoff_at"), name="cutoff_window"),
        # Reason and time exist only for Cancelled events, and then both are required.
        CheckConstraint(
            "(status = 'Cancelled' AND cancelled_at IS NOT NULL"
            f" AND cancellation_reason IS NOT NULL AND {nonblank('cancellation_reason')})"
            " OR (status <> 'Cancelled' AND cancelled_at IS NULL AND cancellation_reason IS NULL)",
            name="cancellation_complete",
        ),
        Index(
            "ix_events_public_start",
            "starts_at",
            "id",
            postgresql_where=text("status = 'Published'"),
        ),
        Index("ix_events_owner", "owner_id", "status", "starts_at", "id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    owner_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    title: Mapped[str]
    description: Mapped[str]
    location: Mapped[str]
    starts_at: Mapped[datetime]
    ends_at: Mapped[datetime]
    capacity: Mapped[int]
    cutoff_at: Mapped[datetime]
    image_url: Mapped[str | None]
    status: Mapped[str] = mapped_column(server_default=EventStatus.DRAFT)
    version: Mapped[int] = mapped_column(BigInteger, server_default=text("1"))
    cancellation_reason: Mapped[str | None]
    cancelled_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class EventTag(Base):
    __tablename__ = "event_tags"
    __table_args__ = (Index("ix_event_tags_tag", "tag_id", "event_id"),)

    event_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("events.id"), primary_key=True)
    tag_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tags.id"), primary_key=True)


class EventReview(Base):
    __tablename__ = "event_reviews"
    __table_args__ = (
        CheckConstraint(one_of("kind", ReviewKind), name="kind"),
        CheckConstraint(one_of("status", ReviewStatus), name="status"),
        CheckConstraint("base_event_version >= 1", name="base_event_version_positive"),
        CheckConstraint("version >= 1", name="version_positive"),
        CheckConstraint(nonblank("proposed_title"), name="proposed_title_nonblank"),
        CheckConstraint(nonblank("proposed_description"), name="proposed_description_nonblank"),
        CheckConstraint(nonblank("proposed_location"), name="proposed_location_nonblank"),
        CheckConstraint("proposed_capacity > 0", name="proposed_capacity_positive"),
        CheckConstraint(
            nonblank_if_present("proposed_image_url"), name="proposed_image_url_nonblank"
        ),
        CheckConstraint("proposed_ends_at > proposed_starts_at", name="ends_after_start"),
        CheckConstraint(
            _cutoff_window("proposed_starts_at", "proposed_cutoff_at"), name="cutoff_window"
        ),
        CheckConstraint(final_decision(_OPEN_REVIEW, "reviewer_id"), name="decision_complete"),
        # Only an open Published revision can be invalidated (event cancellation).
        CheckConstraint(
            "invalidated_at IS NULL"
            f" OR (kind = 'PublishedRevision' AND status IN ({_OPEN_REVIEW}))",
            name="invalidation_scope",
        ),
        Index(
            "uq_event_reviews_open",
            "event_id",
            unique=True,
            postgresql_where=text(_OPEN_REVIEW_ROW),
        ),
        Index(
            "ix_event_reviews_queue",
            "submitted_at",
            "id",
            postgresql_where=text(_OPEN_REVIEW_ROW),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    event_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("events.id"))
    kind: Mapped[str]
    status: Mapped[str] = mapped_column(server_default=ReviewStatus.PENDING_REVIEW)
    base_event_version: Mapped[int] = mapped_column(BigInteger)
    version: Mapped[int] = mapped_column(BigInteger, server_default=text("1"))
    proposed_title: Mapped[str]
    proposed_description: Mapped[str]
    proposed_location: Mapped[str]
    proposed_starts_at: Mapped[datetime]
    proposed_ends_at: Mapped[datetime]
    proposed_capacity: Mapped[int]
    proposed_cutoff_at: Mapped[datetime]
    proposed_image_url: Mapped[str | None]
    submitted_at: Mapped[datetime] = mapped_column(server_default=func.now())
    reviewer_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"))
    decision_note: Mapped[str | None]
    decided_at: Mapped[datetime | None]
    invalidated_at: Mapped[datetime | None]


class ReviewTag(Base):
    __tablename__ = "review_tags"

    review_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("event_reviews.id"), primary_key=True
    )
    tag_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tags.id"), primary_key=True)
