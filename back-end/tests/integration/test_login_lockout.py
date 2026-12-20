# ruff: noqa: S105, S106 (test passwords only)
"""F01-EXT optional lockout (#181; PA2 FR-04, BR-18, AC-F01-3, UC-02 E2; change request #180)."""

from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from identity_support import SECRET, T0
from sqlalchemy import Engine, delete, select
from support import add_user

from app.core.clock import FixedClock, get_clock
from app.core.config import get_security_settings
from app.core.database import build_session_factory, get_store
from app.core.passwords import PasswordHasher, get_password_hasher
from app.core.store import SQLAlchemyStore
from app.main import create_app
from app.models import EligibleStudent, TokenRevocation, User

LOGIN = "/api/auth/login"
PASSWORD = "A1aaaaaa"
WRONG = "B2bbbbbb"
EMAIL = "lock01@demo.campushub.test"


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
        db.execute(delete(EligibleStudent))
    monkeypatch.setenv("JWT_SECRET", SECRET)
    get_security_settings.cache_clear()
    hasher = PasswordHasher(4)
    app = create_app()
    app.dependency_overrides[get_store] = lambda: SQLAlchemyStore(build_session_factory(engine))
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_password_hasher] = lambda: hasher
    yield TestClient(app, raise_server_exceptions=False)
    get_security_settings.cache_clear()


def make_user(engine: Engine, email: str = EMAIL, **values: Any) -> int:
    values.setdefault("password_hash", PasswordHasher(4).hash(PASSWORD))
    with engine.begin() as db:
        return add_user(db, email, **values)


def state(engine: Engine, email: str = EMAIL) -> tuple[int, Any]:
    with engine.connect() as db:
        row = db.execute(
            select(User.failed_login_attempts, User.locked_until).where(User.email == email)
        ).one()
    return row.failed_login_attempts, row.locked_until


def attempt(client: TestClient, password: str, email: str = EMAIL) -> Any:
    return client.post(LOGIN, json={"email": email, "password": password})


def fail(client: TestClient, times: int, email: str = EMAIL) -> None:
    for _ in range(times):
        assert attempt(client, WRONG, email).status_code == 401


def test_four_wrong_passwords_stay_invalid_credentials_and_the_fifth_starts_the_lock(
    client: TestClient, engine: Engine, clock: FixedClock
) -> None:
    make_user(engine)
    for count in range(1, 5):
        response = attempt(client, WRONG)
        assert response.status_code == 401
        assert response.json()["error"]["code"] == "invalid_credentials"
        assert state(engine) == (count, None)
    fifth = attempt(client, WRONG)
    assert fifth.status_code == 401
    assert fifth.json()["error"]["code"] == "invalid_credentials"
    assert state(engine) == (5, clock.now() + timedelta(minutes=15))


def test_while_locked_even_the_right_password_is_refused_with_a_wait_time(
    client: TestClient, engine: Engine, clock: FixedClock
) -> None:
    make_user(engine)
    fail(client, 5)
    clock.set(T0 + timedelta(minutes=5))
    response = attempt(client, PASSWORD)
    assert response.status_code == 429
    assert response.json() == {
        "error": {
            "code": "account_locked",
            "message": "Too many failed sign-in attempts. Try again later.",
            "retryAfterSeconds": 600,
        }
    }
    assert response.headers["Retry-After"] == "600"
    assert "accessToken" not in response.text
    assert state(engine)[0] == 5  # a refused attempt is not counted again


def test_the_lock_holds_at_14_59_and_ends_at_15_01_with_the_counter_reset(
    client: TestClient, engine: Engine, clock: FixedClock
) -> None:
    make_user(engine)
    fail(client, 5)
    clock.set(T0 + timedelta(minutes=14, seconds=59))
    held = attempt(client, PASSWORD)
    assert held.status_code == 429
    assert held.json()["error"]["retryAfterSeconds"] == 1
    clock.set(T0 + timedelta(minutes=15, seconds=1))
    assert attempt(client, PASSWORD).status_code == 200
    assert state(engine) == (0, None)


def test_a_wrong_password_after_the_lock_ended_counts_from_one(
    client: TestClient, engine: Engine, clock: FixedClock
) -> None:
    make_user(engine)
    fail(client, 5)
    clock.set(T0 + timedelta(minutes=16))
    assert attempt(client, WRONG).status_code == 401
    assert state(engine) == (1, None)


def test_a_right_password_before_the_threshold_resets_the_counter(
    client: TestClient, engine: Engine
) -> None:
    make_user(engine)
    fail(client, 4)
    assert attempt(client, PASSWORD).status_code == 200
    assert state(engine) == (0, None)
    fail(client, 4)
    assert attempt(client, PASSWORD).status_code == 200


def test_simultaneous_wrong_passwords_are_all_counted_and_never_pass_the_threshold(
    client: TestClient, engine: Engine
) -> None:
    make_user(engine)
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda _: attempt(client, WRONG).status_code, range(8)))
    assert sorted(results) == [401] * 5 + [429] * 3
    assert state(engine)[0] == 5


def test_unknown_email_and_disabled_accounts_behave_as_before(
    client: TestClient, engine: Engine
) -> None:
    make_user(engine, "off@demo.campushub.test", status="Disabled")
    unknown = attempt(client, WRONG, "nobody@demo.campushub.test")
    assert unknown.status_code == 401
    assert unknown.json()["error"]["code"] == "invalid_credentials"
    for _ in range(7):  # a Disabled account is never locked and never reveals its state
        response = attempt(client, WRONG, "off@demo.campushub.test")
        assert response.status_code == 401
        assert response.json()["error"]["code"] == "invalid_credentials"
    assert state(engine, "off@demo.campushub.test") == (0, None)
    right = attempt(client, PASSWORD, "off@demo.campushub.test")
    assert right.status_code == 403
    assert right.json()["error"]["code"] == "account_disabled"


def test_other_accounts_are_not_locked_by_one_account_failures(
    client: TestClient, engine: Engine
) -> None:
    make_user(engine)
    make_user(engine, "other@demo.campushub.test")
    fail(client, 5)
    assert attempt(client, PASSWORD, "other@demo.campushub.test").status_code == 200


def test_the_lock_response_does_not_leak_the_password_or_hash(
    client: TestClient, engine: Engine
) -> None:
    make_user(engine)
    fail(client, 5)
    body = attempt(client, PASSWORD).text
    assert PASSWORD not in body
    assert "argon2" not in body.lower()
    assert "hash" not in body.lower()
