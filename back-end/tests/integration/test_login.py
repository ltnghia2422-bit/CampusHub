# ruff: noqa: S105, S106 (test passwords only)
"""POST /api/auth/login and GET /api/auth/me (CH-102; PA2 UC-02, FR-03/04/06; PA4 TC-03/04/79)."""

import logging
from collections.abc import Iterator
from datetime import timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from identity_support import SECRET, T0, tokens_for
from sqlalchemy import Engine, delete, func, insert, select, update
from support import add_user

from app.core.clock import FixedClock, get_clock
from app.core.config import get_security_settings
from app.core.database import build_session_factory, get_store
from app.core.passwords import PasswordHasher, get_password_hasher
from app.core.store import SQLAlchemyStore
from app.main import create_app
from app.models import EligibleStudent, TokenRevocation, User

LOGIN = "/api/auth/login"
ME = "/api/auth/me"
PASSWORD = "A1aaaaaa"
GENERIC = {"error": {"code": "invalid_credentials", "message": "Incorrect email or password."}}


class SpyHasher(PasswordHasher):
    def __init__(self) -> None:
        super().__init__(4)
        self.verified: list[str] = []

    def verify(self, password: str, password_hash: str) -> bool:
        self.verified.append(password_hash)
        return super().verify(password, password_hash)


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(T0)


@pytest.fixture
def hasher() -> SpyHasher:
    return SpyHasher()


@pytest.fixture
def client(
    engine: Engine, clock: FixedClock, hasher: SpyHasher, monkeypatch: pytest.MonkeyPatch
) -> Iterator[TestClient]:
    with engine.begin() as db:
        db.execute(delete(TokenRevocation))
        db.execute(delete(User))
        db.execute(delete(EligibleStudent))
    monkeypatch.setenv("JWT_SECRET", SECRET)
    get_security_settings.cache_clear()
    store = SQLAlchemyStore(build_session_factory(engine))
    app = create_app()
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_password_hasher] = lambda: hasher
    yield TestClient(app, raise_server_exceptions=False)
    get_security_settings.cache_clear()


def make_user(engine: Engine, hasher: PasswordHasher, email: str, **values: Any) -> int:
    values.setdefault("password_hash", hasher.hash(PASSWORD))
    with engine.begin() as db:
        return add_user(db, email, **values)


def counts(engine: Engine) -> tuple[int, int]:
    with engine.connect() as db:
        users = db.scalar(select(func.count()).select_from(User))
        revoked = db.scalar(select(func.count()).select_from(TokenRevocation))
    return int(users or 0), int(revoked or 0)


def login(client: TestClient, email: str, password: str = PASSWORD) -> Any:
    return client.post(LOGIN, json={"email": email, "password": password})


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_TC_03_login_issues_a_signed_token_of_at_most_sixty_minutes(
    client: TestClient, engine: Engine, hasher: SpyHasher, clock: FixedClock
) -> None:
    user_id = make_user(engine, hasher, "usr01@demo.campushub.test")

    response = login(client, "usr01@demo.campushub.test")

    assert response.status_code == 200
    data = response.json()
    assert data["tokenType"] == "Bearer"
    assert data["expiresAt"] == "2030-01-10T10:00:00+07:00"
    claims = tokens_for(clock).decode(data["accessToken"])
    assert claims.user_id == user_id
    assert claims.expires_at - claims.issued_at <= timedelta(minutes=60)
    assert claims.expires_at.isoformat() == data["expiresAt"]
    assert data["user"]["id"] == user_id
    assert data["user"]["email"] == "usr01@demo.campushub.test"


def test_TC_03_the_email_is_normalized_before_the_lookup(
    client: TestClient, engine: Engine, hasher: SpyHasher
) -> None:
    make_user(engine, hasher, "stu01@demo.campushub.test")

    assert login(client, " STU01@DEMO.CAMPUSHUB.TEST ").status_code == 200


def test_TC_03_each_login_gets_a_distinct_jti(
    client: TestClient, engine: Engine, hasher: SpyHasher, clock: FixedClock
) -> None:
    make_user(engine, hasher, "a@x.test")

    first = login(client, "a@x.test").json()["accessToken"]
    second = login(client, "a@x.test").json()["accessToken"]

    assert tokens_for(clock).decode(first).token_id != tokens_for(clock).decode(second).token_id


def test_TC_03_a_student_organizer_keeps_both_capabilities(
    client: TestClient, engine: Engine, hasher: SpyHasher
) -> None:
    with engine.begin() as db:
        db.execute(insert(EligibleStudent).values(mssv="20000011"))
    make_user(engine, hasher, "org03@demo.campushub.test", mssv="20000011", organizer_enabled=True)

    user = login(client, "org03@demo.campushub.test").json()["user"]

    assert (user["isStudent"], user["canOrganize"], user["canAdminister"]) == (True, True, False)
    assert user["mssv"] == "20000011"


def test_TC_03_an_admin_can_administer(
    client: TestClient, engine: Engine, hasher: SpyHasher
) -> None:
    make_user(engine, hasher, "adm01@demo.campushub.test", admin_enabled=True)

    user = login(client, "adm01@demo.campushub.test").json()["user"]

    assert (user["isStudent"], user["canOrganize"], user["canAdminister"]) == (False, False, True)


def test_TC_03_the_issued_token_authenticates_a_protected_read(
    client: TestClient, engine: Engine, hasher: SpyHasher
) -> None:
    user_id = make_user(engine, hasher, "a@x.test")
    token = login(client, "a@x.test").json()["accessToken"]

    response = client.get(ME, headers=bearer(token))

    assert response.status_code == 200
    assert response.json()["id"] == user_id


def test_TC_79_the_token_works_at_3599_seconds_and_not_at_3600(
    client: TestClient, engine: Engine, hasher: SpyHasher, clock: FixedClock
) -> None:
    make_user(engine, hasher, "a@x.test")
    token = login(client, "a@x.test").json()["accessToken"]

    clock.set(T0 + timedelta(seconds=3599))
    assert client.get(ME, headers=bearer(token)).status_code == 200
    clock.set(T0 + timedelta(seconds=3600))
    expired = client.get(ME, headers=bearer(token))

    assert expired.status_code == 401
    assert expired.json()["error"]["code"] == "invalid_token"


def test_TC_04_every_credential_failure_that_hides_state_looks_the_same(
    client: TestClient, engine: Engine, hasher: SpyHasher
) -> None:
    make_user(engine, hasher, "stu01@demo.campushub.test")
    make_user(engine, hasher, "dis01@demo.campushub.test", status="Disabled")
    before = counts(engine)

    wrong_password = login(client, "stu01@demo.campushub.test", "Wrong1234")
    unknown_email = login(client, "unknown@demo.campushub.test")
    disabled_wrong = login(client, "dis01@demo.campushub.test", "Wrong1234")

    for response in (wrong_password, unknown_email, disabled_wrong):
        assert response.status_code == 401
        assert response.json() == GENERIC
        assert "accessToken" not in response.text
        assert "set-cookie" not in response.headers
    assert counts(engine) == before


def test_TC_04_a_disabled_account_with_the_right_password_is_forbidden(
    client: TestClient, engine: Engine, hasher: SpyHasher
) -> None:
    make_user(engine, hasher, "dis01@demo.campushub.test", status="Disabled")

    response = login(client, "dis01@demo.campushub.test")

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "account_disabled"
    assert "accessToken" not in response.text


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "", "password": ""},
        {"email": "", "password": PASSWORD},
        {"email": "   ", "password": PASSWORD},
        {"email": "a@x.test", "password": ""},
        {"email": "a@x.test"},
        {"password": PASSWORD},
        {"email": None, "password": PASSWORD},
        {"email": "a@x.test", "password": PASSWORD, "remember": True},
    ],
)
def test_TC_04_blank_missing_or_unknown_fields_are_a_validation_error(
    client: TestClient, payload: dict[str, Any]
) -> None:
    response = client.post(LOGIN, json=payload)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_a_password_outside_the_signup_profile_is_just_wrong_not_invalid(
    client: TestClient, engine: Engine, hasher: SpyHasher
) -> None:
    make_user(engine, hasher, "a@x.test")

    response = login(client, "a@x.test", "x")

    assert (response.status_code, response.json()) == (401, GENERIC)


def test_an_unknown_email_still_costs_one_password_check(
    client: TestClient, hasher: SpyHasher
) -> None:
    login(client, "nobody@x.test")

    assert hasher.verified == [hasher.dummy_hash]


def test_the_password_is_checked_before_the_status_is_looked_at(
    client: TestClient, engine: Engine, hasher: SpyHasher
) -> None:
    make_user(engine, hasher, "dis@x.test", status="Disabled")

    login(client, "dis@x.test", "Wrong1234")

    assert len(hasher.verified) == 1


def test_login_leaks_no_hash_secret_or_password(
    client: TestClient, engine: Engine, hasher: SpyHasher, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    make_user(engine, hasher, "a@x.test")
    stored = engine.connect().execute(select(User.password_hash)).scalar_one()

    ok = login(client, "a@x.test")
    bad = login(client, "a@x.test", "Wrong1234")

    for text in (ok.text, bad.text, caplog.text):
        assert stored not in text
        assert SECRET not in text
        assert "Wrong1234" not in text
    assert "hash" not in ok.text.lower()
    assert PASSWORD not in caplog.text


def test_me_without_a_token_is_unauthenticated(client: TestClient) -> None:
    response = client.get(ME)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "not_authenticated"


def test_me_reads_the_account_again_on_every_call(
    client: TestClient, engine: Engine, hasher: SpyHasher
) -> None:
    user_id = make_user(engine, hasher, "a@x.test")
    token = login(client, "a@x.test").json()["accessToken"]
    assert client.get(ME, headers=bearer(token)).json()["canOrganize"] is False

    with engine.begin() as db:
        db.execute(update(User).where(User.id == user_id).values(organizer_enabled=True))
    assert client.get(ME, headers=bearer(token)).json()["canOrganize"] is True

    with engine.begin() as db:
        db.execute(update(User).where(User.id == user_id).values(status="Disabled"))
    disabled = client.get(ME, headers=bearer(token))
    assert disabled.status_code == 403
    assert disabled.json()["error"]["code"] == "account_disabled"
