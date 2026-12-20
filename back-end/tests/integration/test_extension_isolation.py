"""Loose coupling of the optional extensions (advanced-features plan v2, principle 1).

F01-F07 must keep working when an extension is switched off (its router is not mounted) or has
not been installed yet (its migration is not applied).
"""

import secrets
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from identity_support import T0, tokens_for
from sqlalchemy import Engine, inspect

from alembic import command
from app.core.clock import FixedClock, get_clock
from app.core.config import get_security_settings, get_settings
from app.core.database import build_session_factory, get_store
from app.core.store import SQLAlchemyStore
from app.core.tokens import get_token_service
from app.main import create_app


@pytest.fixture
def app_settings(database_url, monkeypatch):
    """Fresh signing secret for the default application settings (login reads them)."""
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("JWT_SECRET", secrets.token_hex(32))
    get_settings.cache_clear()
    get_security_settings.cache_clear()
    yield
    get_settings.cache_clear()
    get_security_settings.cache_clear()


EXTENSION_PREFIXES = ("/api/students/me/todos",)


class _NoReleaseTask:
    def tick(self) -> int:
        return 0


def _app(engine: Engine, *, without_extensions: bool) -> FastAPI:
    clock = FixedClock(T0)
    store = SQLAlchemyStore(build_session_factory(engine))
    app = create_app(
        release_task=_NoReleaseTask(),  # type: ignore[arg-type]
        **({"extensions": ()} if without_extensions else {}),
    )
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_token_service] = lambda: tokens_for(clock)
    return app


def _core_flows(client: TestClient) -> None:
    """Register, sign in, read the profile and inbox, and reach the registrations module."""
    email = f"{uuid4().hex}@example.com"
    created = client.post(
        "/api/auth/register",
        json={"email": email, "fullName": "Core User", "password": "Passw0rdA1"},
    )
    assert created.status_code == 201, created.text
    login = client.post("/api/auth/login", json={"email": email, "password": "Passw0rdA1"})
    assert login.status_code == 200, login.text
    headers = {"Authorization": "Bearer " + login.json()["accessToken"]}
    assert client.get("/api/auth/me", headers=headers).json()["email"] == email
    assert client.get("/api/notifications", headers=headers).status_code == 200
    # An account without MSSV is refused by the registrations module itself (a live F04 rule).
    mine = client.get("/api/registrations/me", headers=headers)
    assert mine.status_code == 403
    assert mine.json()["error"]["code"] == "forbidden"
    wrong = client.post("/api/auth/login", json={"email": email, "password": "Wrong0rdA1"})
    assert wrong.status_code == 401
    assert wrong.json()["error"]["code"] == "invalid_credentials"
    assert client.post("/api/auth/logout", headers=headers).status_code == 204


def test_core_features_work_when_extension_routers_are_not_mounted(engine, app_settings):
    app = _app(engine, without_extensions=True)
    paths = set(app.openapi()["paths"])
    assert "/api/auth/login" in paths
    assert not any(path.startswith(EXTENSION_PREFIXES) for path in paths)
    with TestClient(app) as client:
        _core_flows(client)
        assert client.get("/api/students/me/todos").status_code == 404


def test_core_features_work_before_the_extension_migration_is_applied(
    engine, alembic_config, app_settings
):
    command.downgrade(alembic_config, "0005_email_notifications")
    try:
        assert "student_todos" not in inspect(engine).get_table_names()
        with TestClient(_app(engine, without_extensions=False)) as client:
            _core_flows(client)
    finally:
        command.upgrade(alembic_config, "head")
    assert "student_todos" in inspect(engine).get_table_names()


def test_extension_is_mounted_by_default(engine, app_settings):
    paths = set(_app(engine, without_extensions=False).openapi()["paths"])
    assert any(path.startswith(EXTENSION_PREFIXES) for path in paths)
