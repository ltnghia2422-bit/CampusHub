"""Database access for auth; the only layer of this module that touches the database."""

from collections.abc import Collection
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from psycopg.errors import UndefinedColumn
from sqlalchemy import ColumnElement, Select, column, func, insert, select, table, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.exc import IntegrityError, ProgrammingError
from sqlalchemy.orm import aliased

from app.auth.principal import Principal
from app.core.store import Tx
from app.models.identity import (
    EligibleStudent,
    IdentityAction,
    OrganizerRequest,
    RequestStatus,
    TokenRevocation,
    User,
)

# Lockout columns as a Core table, so a User row never loads or inserts them (see models.User).
_LOCKOUT = table("users", column("id"), column("failed_login_attempts"), column("locked_until"))


@dataclass(frozen=True)
class LoginLock:
    attempts: int
    locked_until: datetime | None


EMAIL_UNIQUE = "uq_users_email"
MSSV_UNIQUE = "uq_users_mssv"
PENDING_UNIQUE = "uq_organizer_requests_pending"
PAGE_SIZE = 10
# Serializes every change to the set of Active Admins (PA3 ADR-002 does not name this; Lead
# approved it on #14). The value is arbitrary but fixed: it is "CAMPADM1" read as a number.
ADMIN_SET_LOCK = 0x43414D5041444D31


class EmailTakenError(Exception):
    """The email is already registered (the `uq_users_email` constraint)."""


class MssvTakenError(Exception):
    """The MSSV already belongs to another account (the `uq_users_mssv` constraint)."""


class PendingRequestExistsError(Exception):
    """The applicant already has a Pending request (`uq_organizer_requests_pending`)."""


class IdentityRepository:
    def find_user(self, tx: Tx, user_id: int) -> User | None:
        # The caller's session may already hold this row from before a permission change.
        return tx.session.get(User, user_id, populate_existing=True)

    def is_revoked(self, tx: Tx, token_id: str) -> bool:
        statement = select(TokenRevocation.token_id).where(TokenRevocation.token_id == token_id)
        return tx.session.scalar(statement) is not None

    def find_user_by_email(self, tx: Tx, email: str) -> User | None:
        return tx.session.scalar(select(User).where(User.email == email))

    def find_user_by_email_for_update(self, tx: Tx, email: str) -> User | None:
        """Lock the account row so concurrent logins count their failures one after the other."""
        return tx.session.scalar(select(User).where(User.email == email).with_for_update())

    def login_lock(self, tx: Tx, user_id: int) -> LoginLock | None:
        """The lockout counters, or None when the optional migration 0008 is not applied."""
        statement = select(_LOCKOUT.c.failed_login_attempts, _LOCKOUT.c.locked_until).where(
            _LOCKOUT.c.id == user_id
        )
        try:
            # A Core savepoint: the Session's own one would fire the store's commit guard.
            with tx.session.connection().begin_nested():
                row = tx.session.execute(statement).one()
        except ProgrammingError as error:
            if isinstance(error.orig, UndefinedColumn):
                return None
            raise
        return LoginLock(row.failed_login_attempts, row.locked_until)

    def set_login_failures(
        self, tx: Tx, user_id: int, attempts: int, locked_until: datetime | None
    ) -> None:
        tx.session.execute(
            update(_LOCKOUT)
            .where(_LOCKOUT.c.id == user_id)
            .values(failed_login_attempts=attempts, locked_until=locked_until)
        )

    def email_exists(self, tx: Tx, email: str) -> bool:
        return tx.session.scalar(select(User.id).where(User.email == email)) is not None

    def add_user(self, tx: Tx, email: str, full_name: str, password_hash: str) -> User:
        """Insert an Active account without MSSV or permissions.

        Raises EmailTakenError only for the unique-email constraint; the insert runs in a
        savepoint so the caller's transaction stays usable. Any other failure propagates.
        """
        statement = (
            insert(User)
            .values(email=email, full_name=full_name, password_hash=password_hash)
            .returning(User)
        )
        try:
            # A Core savepoint: the Session's own `begin_nested` would fire the store's
            # commit guard when it is released.
            with tx.session.connection().begin_nested():
                user = tx.session.execute(statement).scalar_one()
        except IntegrityError as error:
            diag = getattr(error.orig, "diag", None)
            if diag is not None and diag.constraint_name == EMAIL_UNIQUE:
                raise EmailTakenError from error
            raise
        return user

    def revoke(self, tx: Tx, principal: Principal) -> None:
        """Record the token as revoked until it would have expired; idempotent per token."""
        statement = (
            pg_insert(TokenRevocation)
            .values(
                token_id=principal.token_id,
                user_id=principal.user_id,
                expires_at=principal.expires_at,
            )
            .on_conflict_do_nothing(index_elements=[TokenRevocation.token_id])
        )
        tx.session.execute(statement)

    def lock_admin_set(self, tx: Tx) -> None:
        """Wait for, then hold until the transaction ends, the lock on the Admin set."""
        tx.session.execute(select(func.pg_advisory_xact_lock(ADMIN_SET_LOCK)))

    def lock_users(self, tx: Tx, user_ids: Collection[int]) -> dict[int, User]:
        """Lock the rows in ascending id order, whoever asks, so two requests cannot wait on
        each other, and read them again (the session may hold stale copies)."""
        statement = (
            select(User)
            .where(User.id.in_(user_ids))
            .order_by(User.id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return {user.id: user for user in tx.session.scalars(statement)}

    def is_eligible(self, tx: Tx, mssv: str) -> bool:
        statement = select(EligibleStudent.mssv).where(EligibleStudent.mssv == mssv)
        return tx.session.scalar(statement) is not None

    def mssv_owner(self, tx: Tx, mssv: str) -> int | None:
        return tx.session.scalar(select(User.id).where(User.mssv == mssv))

    def count_active_admins_except(self, tx: Tx, user_id: int) -> int:
        statement = (
            select(func.count())
            .select_from(User)
            .where(User.id != user_id, User.status == "Active", User.admin_enabled)
        )
        return int(tx.session.scalar(statement) or 0)

    def change_user(self, tx: Tx, user: User, values: dict[str, Any]) -> None:
        """Update the columns and refresh `user`; a taken MSSV raises MssvTakenError.

        The update runs in a Core savepoint, so the failed statement does not poison the
        transaction (and the Session's own savepoint would fire the store's commit guard).
        """
        try:
            with tx.session.connection().begin_nested():
                tx.session.execute(update(User).where(User.id == user.id).values(**values))
        except IntegrityError as error:
            diag = getattr(error.orig, "diag", None)
            if diag is not None and diag.constraint_name == MSSV_UNIQUE:
                raise MssvTakenError from error
            raise
        tx.session.refresh(user)

    def add_identity_action(self, tx: Tx, action: IdentityAction) -> None:
        tx.session.add(action)
        tx.session.flush()

    def find_request(self, tx: Tx, request_id: int) -> OrganizerRequest | None:
        return tx.session.get(OrganizerRequest, request_id, populate_existing=True)

    def lock_request(self, tx: Tx, request_id: int) -> OrganizerRequest | None:
        """Lock the request row and read it again. Always taken after the `users` rows."""
        statement = (
            select(OrganizerRequest)
            .where(OrganizerRequest.id == request_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return tx.session.scalar(statement)

    def find_pending_request(self, tx: Tx, applicant_id: int) -> OrganizerRequest | None:
        statement = select(OrganizerRequest).where(
            OrganizerRequest.applicant_id == applicant_id,
            OrganizerRequest.status == RequestStatus.PENDING,
        )
        return tx.session.scalar(statement.execution_options(populate_existing=True))

    def add_request(
        self, tx: Tx, applicant_id: int, note: str | None, submitted_at: datetime
    ) -> OrganizerRequest:
        """Insert a Pending request; raises PendingRequestExistsError if one already exists."""
        statement = (
            insert(OrganizerRequest)
            .values(
                applicant_id=applicant_id,
                request_note=note,
                status=RequestStatus.PENDING,
                submitted_at=submitted_at,
            )
            .returning(OrganizerRequest)
        )
        try:
            with tx.session.connection().begin_nested():
                return tx.session.execute(statement).scalar_one()
        except IntegrityError as error:
            diag = getattr(error.orig, "diag", None)
            if diag is not None and diag.constraint_name == PENDING_UNIQUE:
                raise PendingRequestExistsError from error
            raise

    def decide_request(
        self,
        tx: Tx,
        request: OrganizerRequest,
        status: RequestStatus,
        admin_id: int,
        note: str,
        decided_at: datetime,
    ) -> None:
        tx.session.execute(
            update(OrganizerRequest)
            .where(OrganizerRequest.id == request.id)
            .values(status=status, decided_by=admin_id, decision_note=note, decided_at=decided_at)
        )
        tx.session.refresh(request)

    def search_accounts(
        self,
        tx: Tx,
        q: str,
        status: str | None,
        capability: str | None,
        page: int,
    ) -> tuple[list[User], int]:
        conditions: list[ColumnElement[bool]] = []
        if q:
            pattern = _like(q)
            conditions.append(
                User.full_name.ilike(pattern, escape="\\")
                | User.email.ilike(pattern, escape="\\")
                | func.coalesce(User.mssv, "").ilike(pattern, escape="\\")
            )
        if status is not None:
            conditions.append(User.status == status)
        if capability == "student":
            conditions.append(User.mssv.is_not(None))
        elif capability == "organizer":
            conditions.append(User.organizer_enabled.is_(True))
        elif capability == "admin":
            conditions.append(User.admin_enabled.is_(True))
        total = tx.session.scalar(select(func.count()).select_from(User).where(*conditions))
        statement = select(User).where(*conditions).order_by(User.id)
        users: list[User] = _page(tx, statement, page)
        return users, int(total or 0)

    def list_unassigned_students(self, tx: Tx, q: str, page: int) -> tuple[list[str], int]:
        conditions: list[ColumnElement[bool]] = [
            ~select(User.id).where(User.mssv == EligibleStudent.mssv).exists()
        ]
        if q:
            conditions.append(EligibleStudent.mssv.ilike(_like(q), escape="\\"))
        total = tx.session.scalar(
            select(func.count()).select_from(EligibleStudent).where(*conditions)
        )
        statement = select(EligibleStudent.mssv).where(*conditions).order_by(EligibleStudent.mssv)
        found: list[str] = _page(tx, statement, page)
        return found, int(total or 0)

    def list_requests(
        self, tx: Tx, status: str | None, page: int
    ) -> tuple[list[tuple[OrganizerRequest, User, User | None]], int]:
        applicant, decider = aliased(User), aliased(User)
        conditions: list[ColumnElement[bool]] = []
        if status is not None:
            conditions.append(OrganizerRequest.status == status)
        total = tx.session.scalar(
            select(func.count()).select_from(OrganizerRequest).where(*conditions)
        )
        statement = (
            select(OrganizerRequest, applicant, decider)
            .join(applicant, applicant.id == OrganizerRequest.applicant_id)
            .outerjoin(decider, decider.id == OrganizerRequest.decided_by)
            .where(*conditions)
            .order_by(OrganizerRequest.submitted_at, OrganizerRequest.id)
            .offset((page - 1) * PAGE_SIZE)
            .limit(PAGE_SIZE)
        )
        rows: list[tuple[OrganizerRequest, User, User | None]] = [
            (row[0], row[1], row[2]) for row in tx.session.execute(statement)
        ]
        return rows, int(total or 0)


def _like(q: str) -> str:
    """A contains-pattern in which `%`, `_` and the escape character stand for themselves."""
    escaped = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def _page(tx: Tx, statement: Select[Any], page: int) -> list[Any]:
    paged = statement.offset((page - 1) * PAGE_SIZE).limit(PAGE_SIZE)
    return list(tx.session.scalars(paged))
