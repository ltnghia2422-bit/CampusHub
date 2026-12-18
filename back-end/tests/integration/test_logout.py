# ruff: noqa: S105, S106 (test passwords only)
"""POST /api/auth/logout (CH-103; PA2 UC-20, FR-05; PA4 TC-05, TC-78)."""

from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from typing import Any

import pytest
from fastapi.testclient import TestClient
from identity_support import SECRET, T0, tokens_for
from sqlalchemy import Engine, delete, select
from support import add_user

from app.auth.principal import Principal
from app.auth.repository import IdentityRepository
from app.core.clock import FixedClock, get_clock
from app.core.config import get_security_settings
from app.core.database import build_session_factory, get_store
from app.core.passwords import PasswordHasher, get_password_hasher
from app.core.store import SQLAlchemyStore, transaction
from app.main import create_app
from app.models import TokenRevocation, User

LOGOUT = "/api/auth/logout"
LOGIN = "/api/auth/login"
ME = "/api/auth/me"
PASSWORD = "A1aaaaaa"
HASHER = PasswordHasher(4)
INVALID = {"error": {"code": "invalid_token", "message": "Invalid or expired token."}}


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(T0)


@pytest.fixture
def client(
    engine: Engine, clock: FixedClock, monkeypatch: pytest.MonkeyPatch
) -> Iterator[TestClient]:
    with engine.begin() as db:
        db.execute(delete(TokenRevocation))
        db.execute(delete(User))
    monkeypatch.setenv("JWT_SECRET", SECRET)
    get_security_settings.cache_clear()
    store = SQLAlchemyStore(build_session_factory(engine))
    app = create_app()
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_password_hasher] = lambda: HASHER
    yield TestClient(app, raise_server_exceptions=False)
    get_security_settings.cache_clear()


def make_user(engine: Engine, email: str = "stu01@demo.campushub.test", **values: Any) -> int:
    values.setdefault("password_hash", HASHER.hash(PASSWORD))
    with engine.begin() as db:
        return add_user(db, email, **values)


def sign_in(client: TestClient, email: str = "stu01@demo.campushub.test") -> str:
    response = client.post(LOGIN, json={"email": email, "password": PASSWORD})
    assert response.status_code == 200
    return str(response.json()["accessToken"])


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def revocations(engine: Engine) -> list[TokenRevocation]:
    with engine.connect() as db:
        rows = db.execute(select(TokenRevocation)).all()
        return [TokenRevocation(**row._mapping) for row in rows]


def test_TC_05_logout_stores_one_revocation_for_the_token(
    client: TestClient, engine: Engine, clock: FixedClock
) -> None:
    user_id = make_user(engine)
    token = sign_in(client)
    claims = tokens_for(clock).decode(token)
    clock.advance(timedelta(seconds=60))

    response = client.post(LOGOUT, headers=bearer(token))

    assert response.status_code == 204
    assert response.content == b""
    (row,) = revocations(engine)
    assert (row.token_id, row.user_id, row.expires_at) == (
        claims.token_id,
        user_id,
        claims.expires_at,
    )


def test_TC_05_the_token_is_rejected_after_logout_until_it_would_have_expired(
    client: TestClient, engine: Engine, clock: FixedClock
) -> None:
    make_user(engine)
    token = sign_in(client)
    assert client.get(ME, headers=bearer(token)).status_code == 200
    client.post(LOGOUT, headers=bearer(token))
    before = revocations(engine)

    for seconds in (120, 3599):
        clock.set(T0 + timedelta(seconds=seconds))
        response = client.get(ME, headers=bearer(token))
        assert (response.status_code, response.json()) == (401, INVALID)

    assert len(revocations(engine)) == len(before) == 1


def test_TC_05_a_replayed_logout_is_unauthorized_and_changes_nothing(
    client: TestClient, engine: Engine
) -> None:
    make_user(engine)
    token = sign_in(client)
    client.post(LOGOUT, headers=bearer(token))

    replay = client.post(LOGOUT, headers=bearer(token))

    assert (replay.status_code, replay.json()) == (401, INVALID)
    assert len(revocations(engine)) == 1


def test_TC_05_a_fresh_login_after_logout_gets_a_distinct_working_token(
    client: TestClient, engine: Engine, clock: FixedClock
) -> None:
    make_user(engine)
    first = sign_in(client)
    client.post(LOGOUT, headers=bearer(first))

    second = sign_in(client)

    assert tokens_for(clock).decode(first).token_id != tokens_for(clock).decode(second).token_id
    assert client.get(ME, headers=bearer(second)).status_code == 200


def test_logout_ends_only_the_token_it_was_called_with(client: TestClient, engine: Engine) -> None:
    make_user(engine)
    other_user = make_user(engine, "other@demo.campushub.test")
    laptop, phone = sign_in(client), sign_in(client)
    other = sign_in(client, "other@demo.campushub.test")

    client.post(LOGOUT, headers=bearer(laptop))

    assert client.get(ME, headers=bearer(laptop)).status_code == 401
    assert client.get(ME, headers=bearer(phone)).status_code == 200
    assert client.get(ME, headers=bearer(other)).json()["id"] == other_user


def test_logout_without_a_token_is_unauthenticated(client: TestClient, engine: Engine) -> None:
    response = client.post(LOGOUT)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "not_authenticated"
    assert revocations(engine) == []


def test_TC_78_an_expired_token_cannot_log_out_and_stores_nothing(
    client: TestClient, engine: Engine, clock: FixedClock
) -> None:
    make_user(engine)
    token = sign_in(client)
    clock.set(T0 + timedelta(seconds=3600))

    response = client.post(LOGOUT, headers=bearer(token))

    assert (response.status_code, response.json()) == (401, INVALID)
    assert revocations(engine) == []


def test_a_forged_token_cannot_log_out(client: TestClient, engine: Engine) -> None:
    make_user(engine)
    token = sign_in(client)

    response = client.post(LOGOUT, headers=bearer(token[:-2] + "xx"))

    assert response.status_code == 401
    assert revocations(engine) == []


def test_two_simultaneous_logouts_of_one_token_both_succeed_with_one_row(
    client: TestClient, engine: Engine
) -> None:
    make_user(engine)
    token = sign_in(client)
    barrier = Barrier(2)

    def attempt(_: int) -> int:
        barrier.wait()
        return client.post(LOGOUT, headers=bearer(token)).status_code

    with ThreadPoolExecutor(2) as pool:
        statuses = list(pool.map(attempt, range(2)))

    # The replay branch (401) is legitimate when one request finishes before the other
    # authenticates; what must never happen is a 5xx or a second row.
    assert all(status in (204, 401) for status in statuses)
    assert 204 in statuses
    assert len(revocations(engine)) == 1


def test_the_revocation_write_tolerates_an_existing_row(client: TestClient, engine: Engine) -> None:
    """The race window: both requests passed `authenticate`; the second insert must not fail."""
    user_id = make_user(engine)
    principal = Principal(user_id, "jti-1", T0 + timedelta(hours=1))
    store = SQLAlchemyStore(build_session_factory(engine))
    repo = IdentityRepository()

    for _ in range(2):
        with transaction(store) as tx:
            repo.revoke(tx, principal)

    assert [row.token_id for row in revocations(engine)] == ["jti-1"]
