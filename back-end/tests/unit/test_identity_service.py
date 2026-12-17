"""IdentityService decisions; the database is replaced by an in-memory double."""

from dataclasses import FrozenInstanceError, dataclass, fields
from datetime import UTC, datetime, timedelta

import pytest
from pydantic import SecretStr

from app.auth.principal import Principal
from app.auth.service import AccountDisabledError, IdentityService
from app.core.clock import FixedClock
from app.core.errors import ForbiddenError
from app.core.tokens import InvalidTokenError, TokenService

T0 = datetime(2030, 1, 10, 2, 0, tzinfo=UTC)
SECRET = SecretStr("unit-test-signing-secret-of-32-bytes!")
USER = 7


@dataclass
class Row:
    status: str = "Active"
    mssv: str | None = None
    organizer_enabled: bool = False
    admin_enabled: bool = False


class Store:
    def begin(self):
        return object()

    def commit(self, tx):
        pass

    def rollback(self, tx):
        pass


class Repo:
    def __init__(self):
        self.users = {USER: Row()}
        self.revoked: set[str] = set()

    def find_user(self, tx, user_id):
        return self.users.get(user_id)

    def is_revoked(self, tx, token_id):
        return token_id in self.revoked


@pytest.fixture
def clock():
    return FixedClock(T0)


@pytest.fixture
def repo():
    return Repo()


@pytest.fixture
def tokens(clock):
    return TokenService(SECRET, clock)


@pytest.fixture
def identity(repo, tokens, clock):
    return IdentityService(Store(), repo, tokens, clock)


@pytest.fixture
def token(tokens):
    return tokens.issue(USER).token


def test_authenticate_returns_an_immutable_principal(identity, token):
    principal = identity.authenticate(token)

    assert principal.user_id == USER
    assert principal.expires_at == T0 + timedelta(hours=1)
    with pytest.raises(FrozenInstanceError):
        principal.user_id = 8


def test_principal_holds_no_permission():
    assert [field.name for field in fields(Principal)] == ["user_id", "token_id", "expires_at"]


def test_garbage_token_is_rejected(identity):
    with pytest.raises(InvalidTokenError):
        identity.authenticate("not-a-token")


def test_TC_79_token_signed_with_another_secret_is_rejected(identity, clock):
    forged = TokenService(SecretStr("another-signing-secret-of-32-bytes!!!"), clock)

    with pytest.raises(InvalidTokenError):
        identity.authenticate(forged.issue(USER).token)


def test_TC_79_token_is_accepted_one_second_before_expiry(identity, token, clock):
    clock.advance(timedelta(seconds=3599))

    assert identity.authenticate(token).user_id == USER


@pytest.mark.parametrize("age", [3600, 3601])
def test_TC_79_token_is_rejected_from_expiry_on(identity, token, clock, age):
    clock.advance(timedelta(seconds=age))

    with pytest.raises(InvalidTokenError):
        identity.authenticate(token)


def test_revoked_token_is_rejected(identity, repo, token):
    repo.revoked.add(identity.authenticate(token).token_id)

    with pytest.raises(InvalidTokenError):
        identity.authenticate(token)


def test_token_of_a_missing_user_is_rejected(identity, repo, token):
    del repo.users[USER]

    with pytest.raises(InvalidTokenError):
        identity.authenticate(token)


def test_disabled_account_is_forbidden(identity, repo, token):
    repo.users[USER].status = "Disabled"

    with pytest.raises(AccountDisabledError) as caught:
        identity.authenticate(token)

    assert (caught.value.status_code, caught.value.code) == (403, "account_disabled")


CHECKS = {
    "active": lambda identity, p: identity.require_active(object(), p),
    "organizer": lambda identity, p: identity.require_organizer(object(), p),
    "owner": lambda identity, p: identity.require_owner(object(), p, USER),
    "admin": lambda identity, p: identity.require_admin(object(), p),
}


def everything(repo):
    repo.users[USER] = Row(organizer_enabled=True, admin_enabled=True)


@pytest.mark.parametrize("check", CHECKS)
def test_each_check_passes_for_a_current_capability(identity, repo, token, check):
    everything(repo)

    assert CHECKS[check](identity, identity.authenticate(token)).organizer_enabled


@pytest.mark.parametrize("check", CHECKS)
def test_TC_78_each_check_sees_an_account_disabled_after_login(identity, repo, token, check):
    everything(repo)
    principal = identity.authenticate(token)
    repo.users[USER].status = "Disabled"

    with pytest.raises(AccountDisabledError):
        CHECKS[check](identity, principal)


@pytest.mark.parametrize("check", CHECKS)
def test_each_check_sees_a_token_revoked_after_authentication(identity, repo, token, check):
    everything(repo)
    principal = identity.authenticate(token)
    repo.revoked.add(principal.token_id)

    with pytest.raises(InvalidTokenError):
        CHECKS[check](identity, principal)


@pytest.mark.parametrize("check", CHECKS)
def test_each_check_sees_a_token_expired_after_authentication(identity, repo, token, clock, check):
    everything(repo)
    principal = identity.authenticate(token)
    clock.advance(timedelta(hours=1))

    with pytest.raises(InvalidTokenError):
        CHECKS[check](identity, principal)


@pytest.mark.parametrize(
    ("check", "flag"),
    [
        ("organizer", "organizer_enabled"),
        ("owner", "organizer_enabled"),
        ("admin", "admin_enabled"),
    ],
)
def test_TC_78_a_revoked_capability_is_forbidden_at_once(identity, repo, token, check, flag):
    everything(repo)
    principal = identity.authenticate(token)
    CHECKS[check](identity, principal)
    setattr(repo.users[USER], flag, False)

    with pytest.raises(ForbiddenError) as caught:
        CHECKS[check](identity, principal)

    assert caught.value.code == "forbidden"


def test_organizer_who_is_not_the_owner_is_forbidden(identity, repo, token):
    everything(repo)

    with pytest.raises(ForbiddenError):
        identity.require_owner(object(), identity.authenticate(token), USER + 1)


@pytest.mark.parametrize("status", ["Active", "Disabled"])
def test_get_account_reports_state_without_deciding(identity, repo, token, status):
    principal = identity.authenticate(token)
    repo.users[USER] = Row(status=status, mssv="21120001")

    account = identity.get_account(object(), principal)

    assert (account.status, account.mssv) == (status, "21120001")


def test_get_account_rejects_a_revoked_token(identity, repo, token):
    principal = identity.authenticate(token)
    repo.revoked.add(principal.token_id)

    with pytest.raises(InvalidTokenError):
        identity.get_account(object(), principal)


def test_account_reads_the_current_active_account(identity, repo, token):
    principal = identity.authenticate(token)
    repo.users[USER].mssv = "21120001"

    assert identity.account(principal).mssv == "21120001"
