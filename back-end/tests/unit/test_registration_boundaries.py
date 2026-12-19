"""Registration HTTP dependencies and empty history boundaries."""

import secrets
from types import SimpleNamespace
from unittest.mock import Mock

from fastapi.testclient import TestClient

from app.auth.dependencies import get_identity_service
from app.core.database import get_store
from app.main import create_app
from app.registrations import router as registrations_router
from app.registrations.repository import RegistrationRepository
from app.registrations.router import current_principal, get_registration_notifications


def test_no_notification_provider_returns_service_unavailable(monkeypatch):
    monkeypatch.setattr(registrations_router, "get_registration_notifications", lambda: None)
    app = create_app()
    app.dependency_overrides[current_principal] = lambda: SimpleNamespace(user_id=7)
    app.dependency_overrides[get_store] = lambda: Mock()
    app.dependency_overrides[get_identity_service] = lambda: Mock()
    app.dependency_overrides[get_registration_notifications] = lambda: None
    with TestClient(app) as client:
        response = client.post("/api/registrations/events/12")
    assert response.status_code == 503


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
