"""Registration HTTP dependencies and empty history boundaries."""

import secrets
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.auth.dependencies import get_identity_service
from app.core import clock as core_clock
from app.core import database as core_database
from app.core import tokens as core_tokens
from app.core.clock import FixedClock, get_clock
from app.core.database import get_store
from app.main import create_app
from app.registrations import router as registrations_router
from app.registrations.repository import RegistrationRepository
from app.registrations.router import current_principal, get_registration_notifications


def test_no_notification_provider_returns_service_unavailable():
    app = create_app()
    app.dependency_overrides[current_principal] = lambda: SimpleNamespace(user_id=7)
    app.dependency_overrides[get_store] = lambda: Mock()
    app.dependency_overrides[get_identity_service] = lambda: Mock()
    app.dependency_overrides[get_registration_notifications] = lambda: None
    with TestClient(app) as client:
        assert app.state.release_task is None
        response = client.post("/api/registrations/events/12")
    assert response.status_code == 503


def test_lifespan_build_release_task_uses_dependency_overrides(monkeypatch):
    def forbidden(*_args, **_kwargs):
        raise AssertionError("lifespan must use dependency_overrides instead of global defaults")

    monkeypatch.setattr(core_database, "_engine", forbidden)
    monkeypatch.setattr(core_clock, "SystemClock", forbidden)
    monkeypatch.setattr(core_tokens, "get_security_settings", forbidden)

    session = Mock()
    session.scalars.return_value = []
    store = Mock()
    store.begin.return_value = SimpleNamespace(session=session)
    clock = FixedClock(datetime(2026, 5, 1, 9, 0, tzinfo=UTC))

    app = create_app()
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_identity_service] = lambda: Mock()

    with TestClient(app):
        assert app.state.release_task is not None
        assert app.state.release_task.service.store is store
        assert app.state.release_task.service.clock is clock
    store.commit.assert_called_once()


def test_configured_scheduler_without_task_cannot_report_success(monkeypatch):
    monkeypatch.setattr(registrations_router, "get_registration_notifications", lambda: None)
    value = secrets.token_hex(32)
    monkeypatch.setenv("SCHEDULER_SECRET", value)
    with TestClient(create_app()) as client:
        response = client.post(
            "/api/internal/registrations/release", headers={"X-Scheduler-Secret": value}
        )
    assert response.status_code == 503


def test_history_retains_pair_without_change_rows():
    # A left join may supply a null change. Keep the event with an empty history.
    tx = Mock()
    count = Mock()
    count.scalar_one.return_value = 1
    pair = SimpleNamespace(id=17)
    event = SimpleNamespace(id=12)
    tx.session.execute.side_effect = [count, [(pair, event, None)]]
    total, rows = RegistrationRepository().history_page(tx, 7, 0, 10)
    assert total == 1
    assert rows == [(pair, event, [])]
