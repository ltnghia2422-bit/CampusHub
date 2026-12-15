"""Participation, follow and notification tables (PA3 §5.2.13-5.2.17, indexes §5.3.2)."""

from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    Identity,
    Index,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base
from app.models.constraints import nonblank, one_of


class ParticipationStatus(StrEnum):
    PENDING_CONFIRMATION = "PendingConfirmation"
    REGISTERED = "Registered"
    REJECTED_FULL = "RejectedFull"
    CANCELLED_BY_USER = "CancelledByUser"
    CANCELLED_BY_ORGANIZER = "CancelledByOrganizer"


class NoticeKind(StrEnum):
    """PA2 §5.3 codes. N10 triggers nothing and N11 (email) is outside the MVP."""

    N1 = "N1"
    N2 = "N2"
    N3 = "N3"
    N4 = "N4"
    N5 = "N5"
    N6 = "N6"
    N7 = "N7"
    N8 = "N8"
    N9 = "N9"
    PENDING_FULL_FAILURE = "PendingFullFailure"


_CUSTOM = "kind IN ('N8', 'N9')"


class Participation(Base):
    __tablename__ = "participations"
    __table_args__ = (
        # One current record per account and event, across all statuses.
        UniqueConstraint("user_id", "event_id", name="uq_participations_user_id_event_id"),
        CheckConstraint(
            "(attended_at IS NULL AND attended_by IS NULL) OR "
            "(attended_at IS NOT NULL AND attended_by IS NOT NULL AND status = 'Registered')",
            name="attendance_pair",
        ),
        CheckConstraint("cycle_no >= 1", name="cycle_no_positive"),
        CheckConstraint(one_of("status", ParticipationStatus), name="status"),
        Index("ix_participations_event_state", "event_id", "status", "id"),
        Index(
            "ix_participations_pending_fifo",
            "event_id",
            "requested_at",
            "id",
            postgresql_where=text("status = 'PendingConfirmation'"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    event_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("events.id"))
    attended_at: Mapped[datetime | None]
    attended_by: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"))
    cycle_no: Mapped[int]
    status: Mapped[str]
    requested_at: Mapped[datetime]
    changed_at: Mapped[datetime]


class ParticipationChange(Base):
    __tablename__ = "participation_changes"
    __table_args__ = (
        UniqueConstraint(
            "participation_id",
            "change_no",
            name="uq_participation_changes_participation_id_change_no",
        ),
        CheckConstraint("cycle_no >= 1", name="cycle_no_positive"),
        CheckConstraint("change_no >= 1", name="change_no_positive"),
        CheckConstraint(
            f"from_status IS NULL OR {one_of('from_status', ParticipationStatus)}",
            name="from_status",
        ),
        CheckConstraint(one_of("to_status", ParticipationStatus), name="to_status"),
        # Interpretation of PA3 §5.2.14 ("NULL only for the first stored acceptance"):
        # the first stored change is change_no = 1. change_no runs across cycles, so the
        # UNIQUE above deliberately omits cycle_no.
        CheckConstraint("from_status IS NOT NULL OR change_no = 1", name="first_change_only"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    participation_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("participations.id"))
    cycle_no: Mapped[int]
    change_no: Mapped[int]
    from_status: Mapped[str | None]
    to_status: Mapped[str]
    occurred_at: Mapped[datetime]


class Follow(Base):
    __tablename__ = "follows"
    __table_args__ = (Index("ix_follows_organizer", "organizer_id", "follower_id"),)

    follower_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), primary_key=True)
    organizer_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class NotificationMessage(Base):
    __tablename__ = "notification_messages"
    __table_args__ = (
        UniqueConstraint("outcome_key", name="uq_notification_messages_outcome_key"),
        CheckConstraint(nonblank("outcome_key"), name="outcome_key_nonblank"),
        CheckConstraint(one_of("kind", NoticeKind), name="kind"),
        CheckConstraint(nonblank("subject"), name="subject_nonblank"),
        CheckConstraint(nonblank("body"), name="body_nonblank"),
        CheckConstraint(
            f"NOT ({_CUSTOM}) OR (char_length(subject) <= 120 AND char_length(body) <= 2000)",
            name="custom_length",
        ),
        # Only the system-wide notice has no event.
        CheckConstraint("(kind = 'N9') = (event_id IS NULL)", name="event_reference"),
        # Custom messages record their sender; automatic notices have none.
        CheckConstraint(f"({_CUSTOM}) = (sender_id IS NOT NULL)", name="sender"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    outcome_key: Mapped[str]
    kind: Mapped[str]
    event_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("events.id"))
    sender_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"))
    subject: Mapped[str]
    body: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Notification(Base):
    __tablename__ = "notifications"
    __table_args__ = (
        UniqueConstraint(
            "message_id", "recipient_id", name="uq_notifications_message_id_recipient_id"
        ),
        Index("ix_notifications_recipient", "recipient_id", text("id DESC")),
        Index(
            "ix_notifications_unread",
            "recipient_id",
            "id",
            postgresql_where=text("read_at IS NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    message_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("notification_messages.id"))
    recipient_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    read_at: Mapped[datetime | None]
