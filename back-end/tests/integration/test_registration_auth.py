"""Production Registrations dependencies with the test database and clock."""

from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from identity_support import change, revoke
from sqlalchemy import select
from test_auth_dependencies import bearer, published_event
from test_auth_dependencies import clock as clock
from test_auth_dependencies import overrides as overrides
from test_auth_dependencies import signed_in as signed_in

from app.main import create_app
from app.models import Participation


@pytest.fixture
def client(overrides):
    app = create_app()
    app.dependency_overrides.update(overrides)
    with TestClient(app) as http:
        yield http


def test_bearer_contract(client):
    paths = client.get("/openapi.json").json()["paths"]
    operations = [
        ("get", "/api/registrations/me"),
        ("get", "/api/registrations/events/{eventId}/registrants"),
        ("post", "/api/registrations/events/{eventId}"),
        ("post", "/api/registrations/events/{eventId}/cancel"),
        ("get", "/api/events/{event_id}/attendance"),
        ("patch", "/api/events/{event_id}/participants/{user_id}/attendance"),
        ("get", "/api/events/{event_id}/stats"),
        ("get", "/api/organizers/me/stats"),
    ]
    for method, path in operations:
        assert {"HTTPBearer": []} in paths[path][method]["security"]
    assert not paths["/api/internal/registrations/release"]["post"].get("security")


def test_TC_06_current_account(client, engine, signed_in):
    path = "/api/registrations/me"
    assert client.get(path).status_code == 401
    student, token = signed_in(student=True)
    headers = bearer(token.token)
    assert client.get(path, headers=headers).status_code == 200
    change(engine, student, status="Disabled")
    assert client.get(path, headers=headers).json()["error"]["code"] == "account_disabled"
    change(engine, student, status="Active")
    revoke(engine, token)
    assert client.get(path, headers=headers).status_code == 401


@pytest.mark.parametrize("student", [False, True])
def test_no_partial_request_without_notifications(client, engine, signed_in, student):
    from app.registrations.router import get_registration_notifications

    client.app.dependency_overrides[get_registration_notifications] = lambda: None
    owner, _ = signed_in(organizer_enabled=True)
    event = published_event(engine, owner)
    _, token = signed_in(student=student)
    path = f"/api/registrations/events/{event}"
    assert client.post(path).status_code == 401
    response = client.post(path, headers=bearer(token.token))
    assert response.status_code == 503
    with engine.connect() as db:
        assert db.scalar(select(Participation.id).where(Participation.event_id == event)) is None


def test_TC_87_and_f08_recheck_owner(client, engine, signed_in):
    from app.registrations.router import get_registration_notifications

    owner, token = signed_in(organizer_enabled=True)
    _, outsider = signed_in(organizer_enabled=True)
    student, ticket = signed_in(student=True)
    event = published_event(engine, owner)
    notices = Mock()
    client.app.dependency_overrides[get_registration_notifications] = lambda: notices
    path = f"/api/registrations/events/{event}"
    assert client.post(path, headers=bearer(ticket.token)).status_code == 200
    notices.record_outcome.assert_called_once()
    client.app.dependency_overrides[get_registration_notifications] = lambda: None
    root = f"/api/events/{event}"
    mark = root + f"/participants/{student}/attendance"
    headers = bearer(token.token)
    for url in [path + "/registrants", root + "/attendance", root + "/stats"]:
        assert client.get(url, headers=headers).status_code == 200
        assert client.get(url, headers=bearer(outsider.token)).status_code == 403
    assert client.get("/api/organizers/me/stats", headers=headers).status_code == 200
    assert client.patch(mark, headers=headers, json={"attended": True}).status_code == 200
    change(engine, owner, organizer_enabled=False)
    assert client.patch(mark, headers=headers, json={"attended": False}).status_code == 403
    assert client.get("/api/organizers/me/stats", headers=headers).status_code == 403
    cancel = client.post(path + "/cancel", headers=bearer(ticket.token), json={"expectedCycle": 1})
    assert cancel.status_code == 503
    with engine.connect() as db:
        row = db.execute(
            select(Participation.status, Participation.attended_at).where(
                Participation.event_id == event
            )
        ).one()
        assert row.status == "Registered"
        assert row.attended_at is not None
