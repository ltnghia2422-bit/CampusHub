"""NFR-07 input handling (CH-807, #65; PA4 TC-94): injection strings are rejected or inert."""

import secrets
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from identity_support import T0, account, tokens_for
from sqlalchemy import Engine, func, select

from app.core.clock import FixedClock, get_clock
from app.core.database import build_session_factory, get_store
from app.core.store import SQLAlchemyStore
from app.core.tokens import get_token_service
from app.main import create_app
from app.models import User

SQLI = [
    "' OR '1'='1",
    "'; DROP TABLE users; --",
    "1; SELECT pg_sleep(5)--",
    "%' UNION SELECT NULL--",
]
SCRIPT = "<script>alert(1)</script>"


class _NoRelease:
    def tick(self) -> int:
        return 0


@pytest.fixture
def client(engine: Engine) -> TestClient:
    clock = FixedClock(T0)
    store = SQLAlchemyStore(build_session_factory(engine))
    app = create_app(release_task=_NoRelease())  # type: ignore[arg-type]
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_token_service] = lambda: tokens_for(clock)
    return TestClient(app, raise_server_exceptions=False)


def _users(engine: Engine) -> int:
    with engine.connect() as db:
        return int(db.scalar(select(func.count()).select_from(User)) or 0)


@pytest.mark.parametrize("payload", SQLI)
def test_sql_injection_strings_never_reach_the_query_as_code(
    client: TestClient, engine: Engine, payload: str
) -> None:
    uid = account(engine, student=True)
    token = tokens_for(FixedClock(T0)).issue(uid).token
    headers = {"Authorization": f"Bearer {token}"}
    before = _users(engine)

    searched = client.get("/api/events", params={"q": payload})
    assert searched.status_code in (200, 422)
    assert client.get("/api/events", params={"tag": payload}).status_code in (200, 422)
    login = client.post("/api/auth/login", json={"email": payload, "password": payload})
    assert login.status_code in (401, 422)
    assert client.get(f"/api/events/{payload}").status_code == 422
    assert client.get(
        "/api/registrations/me", params={"page": payload}, headers=headers
    ).status_code in (
        200,
        422,
    )
    if searched.status_code == 200:
        assert searched.json()["items"] == []  # nothing is named like the payload
    assert _users(engine) == before  # users table intact


def test_script_text_is_stored_and_returned_as_inert_json_text(
    client: TestClient, engine: Engine
) -> None:
    email = f"{uuid4().hex}@example.com"
    password = secrets.token_hex(6) + "A1"
    created = client.post(
        "/api/auth/register", json={"email": email, "fullName": SCRIPT, "password": password}
    )
    assert created.status_code == 201
    login = client.post("/api/auth/login", json={"email": email, "password": password})
    headers = {"Authorization": "Bearer " + login.json()["accessToken"]}
    me = client.get("/api/auth/me", headers=headers)
    assert me.headers["content-type"].startswith("application/json")
    assert me.json()["fullName"] == SCRIPT  # returned verbatim as JSON; the UI renders text only


@pytest.mark.parametrize(
    "body",
    [
        {"email": "not-an-email", "fullName": "A", "password": "Passw0rdA1"},
        {"email": "a@example.com", "fullName": " ", "password": "Passw0rdA1"},
        {"email": "a@example.com", "fullName": "A", "password": "short"},
        {"email": "a@example.com", "fullName": "A"},
    ],
)
def test_malformed_signup_is_rejected_by_the_server(
    client: TestClient, body: dict[str, str]
) -> None:
    response = client.post("/api/auth/register", json=body)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
