"""POST /api/auth/register (CH-101; PA2 UC-01, FR-01/02, BR-01/18; PA4 TC-01, TC-02, TC-102)."""
# ruff: noqa: S105, S106 (test passwords only)

import logging
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from threading import Barrier
from typing import Any

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import Engine, delete, func, insert, select
from sqlalchemy.exc import IntegrityError

from app.auth.repository import IdentityRepository
from app.auth.service import AuthService, EmailTaken, IdentityService
from app.core.clock import FixedClock
from app.core.config import get_security_settings
from app.core.database import build_session_factory, get_store
from app.core.passwords import PasswordHasher, get_password_hasher
from app.core.store import SQLAlchemyStore
from app.core.tokens import TokenService
from app.main import create_app
from app.models import EligibleStudent, User

URL = "/api/auth/register"
HASHER = PasswordHasher(4)


@pytest.fixture
def client(engine: Engine, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    monkeypatch.setenv("JWT_SECRET", "x" * 40)
    get_security_settings.cache_clear()
    with engine.begin() as db:
        db.execute(delete(User))
    store = SQLAlchemyStore(build_session_factory(engine))
    app = create_app()
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_password_hasher] = lambda: HASHER
    yield TestClient(app, raise_server_exceptions=False)
    get_security_settings.cache_clear()


def body(**values: Any) -> dict[str, Any]:
    return {"email": "stu01@demo.campushub.test", "fullName": "Student One", **values} | (
        {} if "password" in values else {"password": "A1aaaaaa"}
    )


def users(engine: Engine) -> list[User]:
    with engine.connect() as db:
        rows = db.execute(select(User).order_by(User.id)).all()
        return [User(**row._mapping) for row in rows]


def user_count(engine: Engine) -> int:
    with engine.connect() as db:
        return int(db.scalar(select(func.count()).select_from(User)) or 0)


def test_TC_01_signup_creates_an_active_user_without_privileges(
    client: TestClient, engine: Engine
) -> None:
    response = client.post(URL, json=body())

    assert response.status_code == 201
    data = response.json()
    assert data == {
        "id": data["id"],
        "email": "stu01@demo.campushub.test",
        "fullName": "Student One",
        "status": "Active",
        "mssv": None,
        "isStudent": False,
        "canOrganize": False,
        "canAdminister": False,
    }
    (row,) = users(engine)
    assert row.id == data["id"]
    assert (row.status, row.mssv, row.organizer_enabled, row.admin_enabled) == (
        "Active",
        None,
        False,
        False,
    )


def test_signup_returns_no_token_and_no_hash(client: TestClient) -> None:
    response = client.post(URL, json=body())

    text = response.text.lower()
    assert "token" not in text
    assert "hash" not in text
    assert "password" not in text
    assert "authorization" not in {name.lower() for name in response.headers}


def test_the_password_is_stored_as_a_verifiable_hash_not_as_typed(
    client: TestClient, engine: Engine
) -> None:
    client.post(URL, json=body(password="Secret123"))

    (row,) = users(engine)
    assert "Secret123" not in row.password_hash
    assert HASHER.verify("Secret123", row.password_hash)


def test_TC_02_the_email_is_normalized_before_it_is_stored(
    client: TestClient, engine: Engine
) -> None:
    response = client.post(URL, json=body(email="  Stu01@Demo.Campus.Test "))

    assert response.status_code == 201
    assert response.json()["email"] == "stu01@demo.campus.test"
    assert [row.email for row in users(engine)] == ["stu01@demo.campus.test"]


def test_TC_02_a_duplicate_after_normalization_is_a_conflict(
    client: TestClient, engine: Engine
) -> None:
    assert client.post(URL, json=body(email="stu01@demo.campushub.test")).status_code == 201

    response = client.post(URL, json=body(email=" Stu01@Demo.Campushub.Test "))

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "email_taken"
    assert user_count(engine) == 1


@pytest.mark.parametrize("email", ["", "   ", "plain", "a@b", "@x.test", "a b@x.test", "a@@x.test"])
def test_TC_02_a_malformed_email_is_rejected(
    client: TestClient, engine: Engine, email: str
) -> None:
    response = client.post(URL, json=body(email=email))

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert user_count(engine) == 0


@pytest.mark.parametrize("name", ["", "   "])
def test_TC_01_a_blank_full_name_is_rejected(client: TestClient, engine: Engine, name: str) -> None:
    response = client.post(URL, json=body(fullName=name))

    assert response.status_code == 422
    assert user_count(engine) == 0


def test_TC_01_full_name_accepts_120_characters(client: TestClient) -> None:
    name = "Đ" * 120
    response = client.post(URL, json=body(fullName=name))

    assert response.status_code == 201
    assert response.json()["fullName"] == name


@pytest.mark.parametrize("length", [121, 500])
def test_TC_01_oversized_name_does_not_create_account(
    client: TestClient, engine: Engine, length: int
) -> None:
    response = client.post(URL, json=body(fullName="Đ" * length))

    assert response.status_code == 422
    assert user_count(engine) == 0


def test_TC_01_a_one_character_full_name_is_accepted_and_trimmed(
    client: TestClient, engine: Engine
) -> None:
    response = client.post(URL, json=body(fullName="  A  "))

    assert response.status_code == 201
    assert response.json()["fullName"] == "A"


@pytest.mark.parametrize("missing", ["email", "fullName", "password"])
def test_a_missing_field_is_rejected(client: TestClient, engine: Engine, missing: str) -> None:
    payload = body()
    del payload[missing]

    assert client.post(URL, json=payload).status_code == 422
    assert user_count(engine) == 0


@pytest.mark.parametrize("field", ["email", "fullName", "password"])
def test_a_null_field_is_rejected(client: TestClient, engine: Engine, field: str) -> None:
    assert client.post(URL, json=body(**{field: None})).status_code == 422
    assert user_count(engine) == 0


@pytest.mark.parametrize(
    ("password", "accepted"),
    [
        ("A1aaaaa", False),  # PWD-01-L7
        ("A1aaaaaa", True),  # L8
        ("A1aaaaaaa", True),  # L9
        ("A1" + "a" * 61, True),  # L63
        ("A1" + "a" * 62, True),  # L64
        ("A1" + "a" * 63, False),  # L65
        ("abcdefgh", False),  # LET: no digit
        ("12345678", False),  # DIG: no letter
        ("", False),  # EMPTY
    ],
)
def test_TC_102_the_password_profile(
    client: TestClient, engine: Engine, password: str, accepted: bool
) -> None:
    response = client.post(URL, json=body(password=password))

    assert response.status_code == (201 if accepted else 422)
    assert user_count(engine) == (1 if accepted else 0)


def test_a_rejected_password_is_never_echoed_back(client: TestClient) -> None:
    secret = "onlyletters-NotEchoed"
    response = client.post(URL, json=body(password=secret))

    assert response.status_code == 422
    assert secret not in response.text


@pytest.mark.parametrize(
    "extra",
    [
        {"mssv": "20120001"},
        {"isOrganizer": True},
        {"isAdmin": True},
        {"organizerEnabled": True},
        {"status": "Disabled"},
        {"id": 1},
    ],
)
def test_TC_01_a_privilege_or_unknown_field_is_rejected(
    client: TestClient, engine: Engine, extra: dict[str, Any]
) -> None:
    response = client.post(URL, json=body(**extra))

    assert response.status_code == 422
    assert user_count(engine) == 0


def test_signup_never_attaches_an_eligible_mssv(client: TestClient, engine: Engine) -> None:
    with engine.begin() as db:
        db.execute(insert(EligibleStudent).values(mssv="20120001"))
    try:
        assert client.post(URL, json=body(mssv="20120001")).status_code == 422
        assert user_count(engine) == 0
    finally:
        with engine.begin() as db:
            db.execute(delete(EligibleStudent).where(EligibleStudent.mssv == "20120001"))


def test_the_request_body_is_never_logged(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)

    client.post(URL, json=body(password="Hidden12345"))
    client.post(URL, json=body(password="short"))

    assert "Hidden12345" not in caplog.text
    assert "short" not in caplog.text


def test_two_simultaneous_signups_of_one_email_create_one_user(
    client: TestClient, engine: Engine
) -> None:
    barrier = Barrier(2)

    def attempt() -> int:
        barrier.wait()
        return client.post(URL, json=body()).status_code

    with ThreadPoolExecutor(2) as pool:
        statuses = sorted(pool.map(lambda _: attempt(), range(2)))

    assert statuses == [201, 409]
    assert user_count(engine) == 1


def service(engine: Engine) -> AuthService:
    store = SQLAlchemyStore(build_session_factory(engine))
    clock = FixedClock(datetime(2030, 1, 10, tzinfo=UTC))
    tokens = TokenService(SecretStr("x" * 40), clock)
    identity = IdentityService(store, IdentityRepository(), tokens, clock)
    return AuthService(store, IdentityRepository(), HASHER, tokens, identity, clock)


def test_a_duplicate_that_passes_the_fast_check_is_still_a_conflict(
    client: TestClient, engine: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The race window: the pre-check saw no row, the unique index decides."""
    assert client.post(URL, json=body()).status_code == 201
    monkeypatch.setattr(IdentityRepository, "email_exists", lambda *_: False)

    with pytest.raises(EmailTaken):
        service(engine).register("stu01@demo.campushub.test", "Other", "A1aaaaaa")

    assert user_count(engine) == 1


def test_another_constraint_is_not_reported_as_a_duplicate(
    client: TestClient, engine: Engine
) -> None:
    """`ck_users_email_normalized` is a bug in the caller, not a taken email."""
    with pytest.raises(IntegrityError) as caught:
        service(engine).register("Not Normalized@X.test", "Name", "A1aaaaaa")

    assert "ck_users_email_normalized" in str(caught.value.orig)
    assert user_count(engine) == 0
