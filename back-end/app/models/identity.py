"""Identity tables (PA3 §5.2.2-5.2.6)."""

from datetime import datetime
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    Identity,
    Index,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base
from app.models.constraints import nonblank, one_of, trimmed


class AccountStatus(StrEnum):
    ACTIVE = "Active"
    DISABLED = "Disabled"


class RequestStatus(StrEnum):
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"


class EligibleStudent(Base):
    __tablename__ = "eligible_students"
    __table_args__ = (
        CheckConstraint(f"{nonblank('mssv')} AND {trimmed('mssv')}", name="mssv_trimmed"),
    )

    mssv: Mapped[str] = mapped_column(primary_key=True)


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        # Normalized email: lower case without surrounding whitespace.
        CheckConstraint(
            f"{nonblank('email')} AND {trimmed('email')} AND email = lower(email)",
            name="email_normalized",
        ),
        CheckConstraint(nonblank("full_name"), name="full_name_nonblank"),
        CheckConstraint(nonblank("password_hash"), name="password_hash_nonblank"),
        CheckConstraint(one_of("status", AccountStatus), name="status"),
        CheckConstraint("failed_login_attempts >= 0", name="failed_login_attempts_nonnegative"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    full_name: Mapped[str]
    password_hash: Mapped[str]
    status: Mapped[str] = mapped_column(server_default=AccountStatus.ACTIVE)
    mssv: Mapped[str | None] = mapped_column(ForeignKey("eligible_students.mssv"), unique=True)
    organizer_enabled: Mapped[bool] = mapped_column(server_default=text("false"))
    admin_enabled: Mapped[bool] = mapped_column(server_default=text("false"))
    email_notifications_enabled: Mapped[bool] = mapped_column(server_default=text("true"))
    # Optional lockout (PA2 FR-04, BR-18), migration 0008. Deferred and without a server default
    # in the mapping so that inserting or loading a User never touches them: F01 keeps working on
    # a database where the optional migration is not applied. Only the auth repository reads and
    # writes them, through Core statements.
    failed_login_attempts: Mapped[int] = mapped_column(deferred=True)
    locked_until: Mapped[datetime | None] = mapped_column(deferred=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class OrganizerRequest(Base):
    __tablename__ = "organizer_requests"
    __table_args__ = (
        CheckConstraint(
            f"request_note IS NULL OR {nonblank('request_note')}", name="request_note_nonblank"
        ),
        CheckConstraint(one_of("status", RequestStatus), name="status"),
        # Pending has no decision; a final decision has Admin, nonblank note and time.
        CheckConstraint(
            "(status = 'Pending' AND decided_by IS NULL AND decision_note IS NULL"
            " AND decided_at IS NULL)"
            " OR (status <> 'Pending' AND decided_by IS NOT NULL AND decided_at IS NOT NULL"
            f" AND decision_note IS NOT NULL AND {nonblank('decision_note')})",
            name="decision_complete",
        ),
        Index(
            "uq_organizer_requests_pending",
            "applicant_id",
            unique=True,
            postgresql_where=text("status = 'Pending'"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    applicant_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    request_note: Mapped[str | None]
    status: Mapped[str] = mapped_column(server_default=RequestStatus.PENDING)
    submitted_at: Mapped[datetime] = mapped_column(server_default=func.now())
    decided_by: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"))
    decision_note: Mapped[str | None]
    decided_at: Mapped[datetime | None]


class IdentityAction(Base):
    __tablename__ = "identity_actions"
    __table_args__ = (
        CheckConstraint(nonblank("note"), name="note_nonblank"),
        CheckConstraint(one_of("before_status", AccountStatus), name="before_status"),
        CheckConstraint(one_of("after_status", AccountStatus), name="after_status"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    admin_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    target_user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    note: Mapped[str]
    occurred_at: Mapped[datetime] = mapped_column(server_default=func.now())
    before_mssv: Mapped[str | None]
    after_mssv: Mapped[str | None]
    before_organizer: Mapped[bool]
    after_organizer: Mapped[bool]
    before_admin: Mapped[bool]
    after_admin: Mapped[bool]
    before_status: Mapped[str]
    after_status: Mapped[str]


class TokenRevocation(Base):
    __tablename__ = "token_revocations"
    __table_args__ = (CheckConstraint(nonblank("token_id"), name="token_id_nonblank"),)

    token_id: Mapped[str] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    expires_at: Mapped[datetime]
    revoked_at: Mapped[datetime] = mapped_column(server_default=func.now())
