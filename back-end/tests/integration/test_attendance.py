from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session
from test_registration import Caller, read_app
from test_registration import setup_event as setup_event

from app.models import Event, Participation


@pytest.fixture
def roster(engine, setup_event):
    service, event, [student], guest = setup_event()
    service.request_participation(student, event)
    with Session(engine) as db:
        owner = Caller(db.get_one(Event, event).owner_id)
    return service, event, owner, student, guest


def test_FR_56_filter_undo_and_cycle_guard(engine, roster):
    service, event, owner, student, _ = roster
    path = f"/api/events/{event}"
    endpoint = f"{path}/participants/{student.user_id}/attendance"
    url = path + "/attendance"
    with TestClient(read_app(service, student)) as denied:
        assert denied.patch(endpoint, json={"attended": True}).status_code == 403
        assert denied.get(url).status_code == 403
    with TestClient(read_app(service, owner)) as client:
        assert client.get(url).json()["attendanceRate"] is None
        assert client.patch(endpoint, json={"attended": "false"}).status_code == 422
        first = client.patch(endpoint, json={"attended": True}).json()
        assert first["attendedAt"].endswith("+07:00")
        service.clock.advance(timedelta(milliseconds=1))
        assert client.patch(endpoint, json={"attended": True}).json() == first
        with Session(engine) as db:
            assert (
                db.scalar(
                    select(Participation.attended_by).filter_by(
                        event_id=event, user_id=student.user_id
                    )
                )
                == owner.user_id
            )
        page = client.get(url, params={"attended": True}).json()
        assert page["items"][0]["attendedAt"] == first["attendedAt"]
        assert (
            page["total"],
            page["registered"],
            page["attendedCount"],
            page["attendanceRate"],
        ) == (1, 2, 1, 50)
        assert client.get(url, params={"attended": False}).json()["total"] == 1
        assert client.patch(endpoint, json={"attended": False}).json()["attendedAt"] is None
        assert client.patch(endpoint, json={"attended": True}).status_code == 200
        service.cancel_participation(student, event, 1)
        assert client.patch(endpoint, json={"attended": True}).status_code == 409
        service.request_participation(student, event)
        assert (
            client.patch(endpoint, json={"attended": True, "expectedCycle": 1}).status_code == 409
        )
        assert client.get(url).json()["attendedCount"] == 0


def test_FR_56_pending_and_missing(engine, setup_event):
    service, event, _, guest = setup_event()
    service.request_participation(guest, event)
    with Session(engine) as db:
        owner = Caller(db.get_one(Event, event).owner_id)
    with TestClient(read_app(service, owner)) as client:
        for user, code in [(guest, 409), (owner, 404)]:
            url = f"/api/events/{event}/participants/{user.user_id}/attendance"
            assert client.patch(url, json={"attended": True}).status_code == code


@pytest.mark.parametrize("cancel", [True, False])
def test_FR_56_simultaneous_writes(roster, cancel):
    service, event, owner, student, _ = roster
    app = read_app(service, owner)
    url = f"/api/events/{event}/participants/{student.user_id}/attendance"
    barrier = Barrier(2, timeout=20)
    with TestClient(app) as client, ThreadPoolExecutor(2) as pool:

        def write():
            barrier.wait()
            return client.patch(url, json={"attended": True, "expectedCycle": 1})

        future = pool.submit(write)
        if cancel:
            barrier.wait()
            service.cancel_participation(student, event, 1)
            assert future.result().status_code in {200, 409}
        else:
            second = pool.submit(write)
            assert future.result().status_code == second.result().status_code == 200
            assert future.result().json() == second.result().json()
        page = client.get(f"/api/events/{event}/attendance").json()
        assert page["attendedCount"] == (0 if cancel else 1)
