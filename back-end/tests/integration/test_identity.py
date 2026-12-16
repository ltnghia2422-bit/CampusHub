"""IdentityService against PostgreSQL: state is read again inside the caller's transaction."""

import pytest
from identity_support import T0, account, change, revoke, tokens_for
from sqlalchemy import Engine

from app.auth.repository import IdentityRepository
from app.auth.service import AccountDisabledError, IdentityService
from app.core.clock import FixedClock
from app.core.database import build_session_factory
from app.core.errors import ForbiddenError
from app.core.store import SQLAlchemyStore, transaction
from app.core.tokens import InvalidTokenError
from app.models import User


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(T0)


@pytest.fixture
def store(engine: Engine) -> SQLAlchemyStore:
    return SQLAlchemyStore(build_session_factory(engine))


@pytest.fixture
def identity(store: SQLAlchemyStore, clock: FixedClock) -> IdentityService:
    return IdentityService(store, IdentityRepository(), tokens_for(clock), clock)


@pytest.mark.parametrize(
    ("values", "error"),
    [
        ({"organizer_enabled": False}, ForbiddenError),
        ({"status": "Disabled"}, AccountDisabledError),
    ],
)
def test_TC_78_a_change_committed_during_the_transaction_is_seen(
    engine, store, identity, clock, values, error
):
    user_id = account(engine, organizer_enabled=True)
    principal = identity.authenticate(tokens_for(clock).issue(user_id).token)

    with pytest.raises(error), transaction(store) as tx:
        # The business code still holds the row it loaded into this session.
        held = tx.session.get_one(User, user_id)
        assert held.organizer_enabled
        identity.require_organizer(tx, principal)
        change(engine, user_id, **values)
        identity.require_organizer(tx, principal)


def test_a_revocation_committed_during_the_transaction_is_seen(engine, store, identity, clock):
    issued = tokens_for(clock).issue(account(engine))
    principal = identity.authenticate(issued.token)

    with pytest.raises(InvalidTokenError), transaction(store) as tx:
        identity.require_active(tx, principal)
        revoke(engine, issued)
        identity.require_active(tx, principal)


def test_revoking_one_token_leaves_the_other_session_valid(engine, identity, clock):
    user_id = account(engine)
    first, second = (tokens_for(clock).issue(user_id) for _ in range(2))

    revoke(engine, first)

    with pytest.raises(InvalidTokenError):
        identity.authenticate(first.token)
    assert identity.authenticate(second.token).user_id == user_id


def test_checks_do_not_commit_the_callers_transaction(engine, store, identity, clock):
    user_id = account(engine, admin_enabled=True)
    principal = identity.authenticate(tokens_for(clock).issue(user_id).token)
    tx = store.begin()
    tx.session.get_one(User, user_id).full_name = "Uncommitted"

    identity.require_admin(tx, principal)
    store.rollback(tx)

    with transaction(store) as check:
        assert check.session.get_one(User, user_id).full_name == "A"
