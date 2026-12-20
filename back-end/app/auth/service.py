"""Business rules for auth; the only entry point other modules may use."""

import math
from dataclasses import dataclass
from datetime import timedelta
from http import HTTPStatus
from typing import Any

from app.auth.principal import AccountView, Principal
from app.auth.repository import (
    PAGE_SIZE,
    EmailTakenError,
    IdentityRepository,
    MssvTakenError,
    PendingRequestExistsError,
)
from app.core.clock import Clock
from app.core.errors import (
    AppError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
)
from app.core.passwords import PasswordHasher
from app.core.store import TransactionalStore, Tx, transaction
from app.core.tokens import InvalidTokenError, IssuedToken, TokenService
from app.models.identity import AccountStatus, IdentityAction, OrganizerRequest, RequestStatus, User


class AccountDisabledError(ForbiddenError):
    code = "account_disabled"

    def __init__(self) -> None:
        super().__init__("This account is disabled.")


LOCKOUT_THRESHOLD = 5  # consecutive wrong passwords (PA2 FR-04, BR-18; optional enhancement)
LOCKOUT_DURATION = timedelta(minutes=15)


class AccountLockedError(AppError):
    """Login refused during a lockout, even with the right password. HTTP 429 with Retry-After."""

    status_code = HTTPStatus.TOO_MANY_REQUESTS
    code = "account_locked"

    def __init__(self, retry_after_seconds: int) -> None:
        super().__init__("Too many failed sign-in attempts. Try again later.")
        self.retry_after_seconds = retry_after_seconds


def forbidden() -> ForbiddenError:
    return ForbiddenError("You do not have permission to perform this action.")


class IdentityService:
    """Every check reads the account again, so a change applies from the next call (NFR-04).

    The `require_*` methods run inside the caller's transaction and never commit. They do not
    lock the user row.
    """

    def __init__(
        self,
        store: TransactionalStore[Tx],
        repo: IdentityRepository,
        tokens: TokenService,
        clock: Clock,
    ) -> None:
        self._store = store
        self._repo = repo
        self._tokens = tokens
        self._clock = clock

    def authenticate(self, token: str) -> Principal:
        claims = self._tokens.decode(token)
        principal = Principal(claims.user_id, claims.token_id, claims.expires_at)
        self.account(principal)
        return principal

    def account(self, principal: Principal) -> AccountView:
        """The current Active account, read in a transaction of its own."""
        with transaction(self._store) as tx:
            return self.require_active(tx, principal)

    def get_account(self, tx: Tx, principal: Principal) -> AccountView:
        """The current account whatever its status, for callers that decide on it themselves."""
        if self._clock.now() >= principal.expires_at:
            raise InvalidTokenError
        if self._repo.is_revoked(tx, principal.token_id):
            raise InvalidTokenError
        user = self._repo.find_user(tx, principal.user_id)
        if user is None:
            raise InvalidTokenError
        return AccountView(
            AccountStatus(user.status), user.mssv, user.organizer_enabled, user.admin_enabled
        )

    def require_active(self, tx: Tx, principal: Principal) -> AccountView:
        account = self.get_account(tx, principal)
        if account.status != AccountStatus.ACTIVE:
            raise AccountDisabledError
        return account

    def require_organizer(self, tx: Tx, principal: Principal) -> AccountView:
        account = self.require_active(tx, principal)
        if not account.organizer_enabled:
            raise forbidden()
        return account

    def require_owner(self, tx: Tx, principal: Principal, owner_id: int) -> AccountView:
        """A current Organizer acting on their own record (PA3 C5 requireOwner)."""
        account = self.require_organizer(tx, principal)
        if principal.user_id != owner_id:
            raise forbidden()
        return account

    def require_admin(self, tx: Tx, principal: Principal) -> AccountView:
        account = self.require_active(tx, principal)
        if not account.admin_enabled:
            raise forbidden()
        return account


class EmailTaken(ConflictError):
    code = "email_taken"

    def __init__(self) -> None:
        super().__init__("This email is already registered.")


class InvalidCredentialsError(UnauthorizedError):
    """One message for a wrong password, an unknown email and a Disabled account with a wrong
    password, so the response reveals neither which emails exist nor which accounts are Disabled.
    """

    code = "invalid_credentials"

    def __init__(self) -> None:
        super().__init__("Incorrect email or password.")


class MssvTaken(ConflictError):
    code = "mssv_taken"

    def __init__(self) -> None:
        super().__init__("This MSSV is already assigned to another account.")


class LastAdmin(ConflictError):
    code = "last_admin"

    def __init__(self) -> None:
        super().__init__("At least one active Admin must remain.")


class MssvNotEligible(AppError):
    status_code = HTTPStatus.UNPROCESSABLE_ENTITY
    code = "validation_error"

    def __init__(self) -> None:
        super().__init__("This MSSV is not in the eligible student list.")


class AlreadyOrganizer(ConflictError):
    code = "already_organizer"

    def __init__(self) -> None:
        super().__init__("This account already has Organizer permission.")


class AlreadyDecided(ConflictError):
    code = "already_decided"

    def __init__(self) -> None:
        super().__init__("This request has already been decided.")


@dataclass(frozen=True, slots=True)
class Decision:
    request: OrganizerRequest
    applicant: User
    decided_by: User


@dataclass(frozen=True, slots=True)
class AccountChange:
    """An Admin's request; None means "leave as is" (for `mssv` see `mssv_given`)."""

    note: str
    mssv_given: bool = False
    mssv: str | None = None
    is_organizer: bool | None = None
    is_admin: bool | None = None
    status: AccountStatus | None = None

    @property
    def touches_admin_set(self) -> bool:
        return self.is_admin is not None or self.status is not None


@dataclass(frozen=True, slots=True)
class SignedIn:
    user: User
    token: IssuedToken


class AuthService:
    """Account creation (UC-01) and sign-in (UC-02). Admin operations come in later issues."""

    def __init__(
        self,
        store: TransactionalStore[Tx],
        repo: IdentityRepository,
        hasher: PasswordHasher,
        tokens: TokenService,
        identity: IdentityService,
        clock: Clock,
    ) -> None:
        self._store = store
        self._repo = repo
        self._hasher = hasher
        self._tokens = tokens
        self._identity = identity
        self._clock = clock

    def login(self, email: str, password: str) -> SignedIn:
        """Check the password first, then the status (PA4 A10).

        An unknown email is verified against a dummy hash so the time taken is about the same.
        The account row is locked so concurrent attempts are counted one after the other, and
        `clock.now()` is read after the lock. A failed attempt must persist its counter, so it
        commits first and the error is raised after the transaction (PA2 AC-F01-3, optional).
        """
        failure: AppError
        with transaction(self._store) as tx:
            user = self._repo.find_user_by_email_for_update(tx, email)
            if user is None:
                self._hasher.verify(password, self._hasher.dummy_hash)
                raise InvalidCredentialsError
            now = self._clock.now()
            lock = self._repo.login_lock(tx, user.id)  # None: lockout not installed
            locked_until = None if lock is None else lock.locked_until
            active = user.status == AccountStatus.ACTIVE
            if active and locked_until is not None and locked_until > now:
                wait = math.ceil((locked_until - now).total_seconds())
                raise AccountLockedError(wait)
            if not self._hasher.verify(password, user.password_hash):
                if not active or lock is None:
                    raise InvalidCredentialsError
                expired = locked_until is not None  # a lock that has ended starts a new count
                attempts = 1 if expired else lock.attempts + 1
                until = now + LOCKOUT_DURATION if attempts >= LOCKOUT_THRESHOLD else None
                self._repo.set_login_failures(tx, user.id, attempts, until)
                failure = InvalidCredentialsError()
            elif not active:
                raise AccountDisabledError
            else:
                if lock is not None and (lock.attempts or locked_until is not None):
                    self._repo.set_login_failures(tx, user.id, 0, None)
                return SignedIn(user, self._tokens.issue(user.id))
        raise failure

    def me(self, user_id: int) -> User:
        with transaction(self._store) as tx:
            user = self._repo.find_user(tx, user_id)
            if user is None:
                raise InvalidTokenError
            return user

    def register(self, email: str, full_name: str, password: str) -> User:
        """Create an Active User with no MSSV and no permissions (BR-01, BR-03).

        `email` is already normalized and `password` already meets BR-18 (schema checks).
        """
        password_hash = self._hasher.hash(password)  # slow: before any transaction opens
        with transaction(self._store) as tx:
            if self._repo.email_exists(tx, email):
                raise EmailTaken
            try:
                return self._repo.add_user(tx, email, full_name, password_hash)
            except EmailTakenError:
                raise EmailTaken from None

    def logout(self, principal: Principal) -> None:
        """End this session (UC-20): its token stops working until it would have expired.

        Writing the row again for a token already revoked is a no-op, so two simultaneous
        logouts both succeed and leave one row.
        """
        with transaction(self._store) as tx:
            self._repo.revoke(tx, principal)

    def change_account(self, principal: Principal, target_id: int, change: AccountChange) -> User:
        """UC-03: an Admin changes MSSV, Organizer, Admin or status of one account.

        Order, so that no two requests can wait on each other (plan 5.4): reject a caller who
        is not an Admin; take the Admin-set lock if the Admin set may change; lock the actor's
        and the target's rows in ascending id order; check the actor again under the lock;
        then check the rules and write the account and its audit row in this transaction.
        """
        with transaction(self._store) as tx:
            self._identity.require_admin(tx, principal)  # early, so outsiders never wait
            known = self._repo.find_user(tx, target_id)
            if change.touches_admin_set or (known is not None and known.admin_enabled):
                self._repo.lock_admin_set(tx)
            locked = self._repo.lock_users(tx, {principal.user_id, target_id})
            self._identity.require_admin(tx, principal)  # again: it may have just been revoked
            target = locked.get(target_id)
            if target is None:
                raise NotFoundError("Account not found.")
            return self._apply(tx, principal.user_id, target, change)

    def _apply(self, tx: Tx, admin_id: int, target: User, change: AccountChange) -> User:
        after: dict[str, Any] = {
            "mssv": change.mssv if change.mssv_given else target.mssv,
            "organizer_enabled": _pick(change.is_organizer, target.organizer_enabled),
            "admin_enabled": _pick(change.is_admin, target.admin_enabled),
            "status": (change.status or AccountStatus(target.status)).value,
        }
        before: dict[str, Any] = {column: getattr(target, column) for column in after}
        if after == before:
            return target  # nothing to do: no write and no audit row
        if after["mssv"] != before["mssv"] and after["mssv"] is not None:
            if not self._repo.is_eligible(tx, str(after["mssv"])):
                raise MssvNotEligible
            owner = self._repo.mssv_owner(tx, str(after["mssv"]))
            if owner is not None and owner != target.id:
                raise MssvTaken
        stays_active_admin = after["status"] == AccountStatus.ACTIVE and after["admin_enabled"]
        if not self._repo.count_active_admins_except(tx, target.id) + stays_active_admin:
            raise LastAdmin
        try:
            self._repo.change_user(tx, target, after)
        except MssvTakenError:
            raise MssvTaken from None
        self._repo.add_identity_action(
            tx,
            IdentityAction(
                admin_id=admin_id,
                target_user_id=target.id,
                note=change.note,
                before_mssv=before["mssv"],
                after_mssv=after["mssv"],
                before_organizer=before["organizer_enabled"],
                after_organizer=after["organizer_enabled"],
                before_admin=before["admin_enabled"],
                after_admin=after["admin_enabled"],
                before_status=before["status"],
                after_status=after["status"],
            ),
        )
        return target

    def request_organizer(
        self, principal: Principal, note: str | None
    ) -> tuple[OrganizerRequest, bool]:
        """UC-03: ask for Organizer permission. Returns the request and whether it is new.

        The applicant's row is locked first, so two simultaneous submissions take turns: the
        second finds the first one's Pending request and returns it. The unique index remains
        the last line of defence.
        """
        user_id = principal.user_id
        with transaction(self._store) as tx:
            applicant = self._repo.lock_users(tx, {user_id})
            self._identity.require_active(tx, principal)
            if applicant[user_id].organizer_enabled:
                raise AlreadyOrganizer
            pending = self._repo.find_pending_request(tx, user_id)
            if pending is not None:
                return pending, False
            try:
                return self._repo.add_request(tx, user_id, note, self._clock.now()), True
            except PendingRequestExistsError:
                existing = self._repo.find_pending_request(tx, user_id)
                if existing is None:
                    raise
                return existing, False

    def decide_organizer_request(
        self, principal: Principal, request_id: int, approve: bool, note: str
    ) -> Decision:
        """UC-03: an Admin approves or rejects a Pending request, once.

        Lock order, the same on every path: `users` rows by ascending id, then the request.
        """
        with transaction(self._store) as tx:
            self._identity.require_admin(tx, principal)  # early, so outsiders never wait
            known = self._repo.find_request(tx, request_id)
            if known is None:
                raise NotFoundError("Request not found.")
            users = self._repo.lock_users(tx, {principal.user_id, known.applicant_id})
            request = self._repo.lock_request(tx, request_id)
            self._identity.require_admin(tx, principal)  # again: it may have just been revoked
            if request is None:
                raise NotFoundError("Request not found.")
            if request.status != RequestStatus.PENDING:
                raise AlreadyDecided
            applicant, admin = users[request.applicant_id], users[principal.user_id]
            status = RequestStatus.APPROVED if approve else RequestStatus.REJECTED
            self._repo.decide_request(tx, request, status, admin.id, note, self._clock.now())
            if approve and not applicant.organizer_enabled:
                self._grant_organizer(tx, admin.id, applicant, note)
            return Decision(request, applicant, admin)

    def _grant_organizer(self, tx: Tx, admin_id: int, applicant: User, note: str) -> None:
        before = {
            "mssv": applicant.mssv,
            "admin": applicant.admin_enabled,
            "status": applicant.status,
        }
        self._repo.change_user(tx, applicant, {"organizer_enabled": True})
        self._repo.add_identity_action(
            tx,
            IdentityAction(
                admin_id=admin_id,
                target_user_id=applicant.id,
                note=note,
                before_mssv=before["mssv"],
                after_mssv=applicant.mssv,
                before_organizer=False,
                after_organizer=True,
                before_admin=before["admin"],
                after_admin=applicant.admin_enabled,
                before_status=before["status"],
                after_status=applicant.status,
            ),
        )


def _pick[T](requested: T | None, current: T) -> T:
    return current if requested is None else requested


@dataclass(frozen=True, slots=True)
class Listing[T]:
    items: list[T]
    page: int
    total: int
    page_size: int = PAGE_SIZE


class AdminDirectory:
    """Read-only lists for the Admin screen (UC-19). Each call re-checks the Admin."""

    def __init__(
        self, store: TransactionalStore[Tx], repo: IdentityRepository, identity: IdentityService
    ) -> None:
        self._store = store
        self._repo = repo
        self._identity = identity

    def accounts(
        self,
        principal: Principal,
        q: str,
        status: AccountStatus | None,
        capability: str | None,
        page: int,
    ) -> Listing[User]:
        with transaction(self._store) as tx:
            self._identity.require_admin(tx, principal)
            users, total = self._repo.search_accounts(
                tx, q.strip(), None if status is None else status.value, capability, page
            )
            return Listing(users, page, total)

    def eligible_students(self, principal: Principal, q: str, page: int) -> Listing[str]:
        with transaction(self._store) as tx:
            self._identity.require_admin(tx, principal)
            mssv, total = self._repo.list_unassigned_students(tx, q.strip(), page)
            return Listing(mssv, page, total)

    def organizer_requests(
        self, principal: Principal, status: RequestStatus | None, page: int
    ) -> Listing[tuple[OrganizerRequest, User, User | None]]:
        with transaction(self._store) as tx:
            self._identity.require_admin(tx, principal)
            rows, total = self._repo.list_requests(
                tx, None if status is None else status.value, page
            )
            return Listing(rows, page, total)
