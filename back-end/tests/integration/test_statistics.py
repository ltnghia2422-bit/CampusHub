from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from test_registration import Caller, read_app
from test_registration import setup_event as setup_event

from app.models import Event, User


def test_FR_55_owner_scope_and_counts(engine, setup_event):
    service, event, [student], guest = setup_event()
    _, other, _, _ = setup_event()
    with Session(engine) as db:
        owner = Caller(db.get_one(Event, event).owner_id)
    url = f"/api/events/{event}/stats"
    with TestClient(read_app(service, owner)) as client:
        assert client.get(f"/api/events/{other}/stats").status_code == 403
        assert client.get("/api/events/9223372036854775807/stats").status_code == 404
        service.request_participation(guest, event)
        data = client.get(url).json()
        assert data["attendanceRate"] is None
        assert (data["registered"], data["pending"], data["remaining"]) == (1, 1, 1)
        service.request_participation(student, event)
        service.cancel_participation(student, event, 1)
        assert client.get(url).json()["cancelled"] == 1
        service.request_participation(student, event)
        summary = client.get("/api/organizers/me/stats").json()
        assert summary["events"]["Published"] == sum(summary["events"].values()) == 1
        assert (summary["totalRegistrations"], summary["registered"], summary["capacity"]) == (
            3,
            2,
            2,
        )
        assert summary["cancelled"] == summary["remaining"] == 0
    with TestClient(read_app(service, student)) as client:
        assert client.get(url).status_code == 403
        with Session(engine) as db, db.begin():
            db.get_one(User, student.user_id).organizer_enabled = True
        empty = client.get("/api/organizers/me/stats").json()
        assert sum(empty["events"].values()) == empty["totalRegistrations"] == 0
