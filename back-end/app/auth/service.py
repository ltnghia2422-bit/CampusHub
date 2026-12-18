"""Business rules for auth; the only entry point other modules may use."""

from dataclasses import dataclass

from app.auth.principal import AccountView, Principal
from app.auth.repository import EmailTakenError, IdentityRepository
from app.core.clock import Clock
from app.core.errors import ConflictError, ForbiddenError, UnauthorizedError
from app.core.passwords import PasswordHasher
from app.core.store import TransactionalStore, Tx, transaction
from app.core.tokens import InvalidTokenError, IssuedToken, TokenService
from app.models.identity import AccountStatus, User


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
    ) -> None:
        self._store = store
        self._repo = repo
        self._hasher = hasher
        self._tokens = tokens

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
