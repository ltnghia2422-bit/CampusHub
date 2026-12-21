from datetime import timedelta

from identity_support import T0, change
from test_auth_dependencies import bearer
from test_auth_dependencies import clock as clock
from test_auth_dependencies import overrides as overrides
from test_auth_dependencies import registrations as registrations
from test_auth_dependencies import signed_in as signed_in


def test_private_editor_requires_current_organizer_and_ownership(registrations, signed_in, engine):
    owner, token = signed_in(organizer_enabled=True)
    _, other = signed_in(organizer_enabled=True)
    _, student = signed_in(student=True)
    client = registrations
    base = "/api/organizer/events"
    body = {
        "title": "Lab day",
        "description": "Private draft details",
        "location": "Hall A",
        "capacity": 20,
        "starts_at": (T0 + timedelta(days=14)).isoformat(),
        "ends_at": (T0 + timedelta(days=14, hours=2)).isoformat(),
        "image_url": "https://example.org/poster.png",
    }
    created = client.post(base, headers=bearer(token.token), json=body)
    assert created.status_code == 201
    event_id = created.json()["id"]
    path = f"{base}/{event_id}"
    assert client.get(path).status_code == 401
    for forbidden in (student, other):
        response = client.get(path, headers=bearer(forbidden.token))
        assert response.status_code == 403
        assert body["description"] not in response.text
    assert client.get(f"/api/events/{event_id}", headers=bearer(token.token)).status_code == 404
    response = client.get(path, headers=bearer(token.token))
    assert response.status_code == 200
    saved = response.json()
    assert saved["description"] == body["description"]
    assert saved["image_url"] == body["image_url"]
    assert saved["tags"] == []
    assert saved["version"] == created.json()["version"]
    change(engine, owner, organizer_enabled=False)
    assert client.get(path, headers=bearer(token.token)).status_code == 403
