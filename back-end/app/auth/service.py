"""Business rules for auth; the only entry point other modules may use."""

from dataclasses import dataclass
from http import HTTPStatus
from typing import Any

from app.auth.principal import AccountView, Principal
from app.auth.repository import EmailTakenError, IdentityRepository, MssvTakenError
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
from app.models.identity import AccountStatus, IdentityAction, User


class AccountDisabledError(ForbiddenError):
    code = "account_disabled"

    def __init__(self) -> None:
        super().__init__("This account is disabled.")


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
    ) -> None:
        self._store = store
        self._repo = repo
        self._hasher = hasher
        self._tokens = tokens
        self._identity = identity

    def login(self, email: str, password: str) -> SignedIn:
        """Check the password first, then the status (PA4 A10); read-only, nothing is written.

        An unknown email is verified against a dummy hash so the time taken is about the same.
        """
        with transaction(self._store) as tx:
            user = self._repo.find_user_by_email(tx, email)
            stored = user.password_hash if user is not None else self._hasher.dummy_hash
            matches = self._hasher.verify(password, stored)
            if user is None or not matches:
                raise InvalidCredentialsError
            if user.status != AccountStatus.ACTIVE:
                raise AccountDisabledError
            return SignedIn(user, self._tokens.issue(user.id))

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


def _pick[T](requested: T | None, current: T) -> T:
    return current if requested is None else requested
