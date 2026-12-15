"""HTTP races on real PostgreSQL. Identity and notice writers are test fixtures."""

import secrets
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session
from support import before_start
from test_registration import queued, read_app, snapshot
from test_registration import setup_event as setup_event

from app.models import Event, Participation
from app.registrations.repository import RegistrationRepository
from app.registrations.service import PriorityReleaseTask


def lock_gate(event, n, first=None):
    barrier = Barrier(n, timeout=25)
    pids = set()

    class Gate(RegistrationRepository):
        def __init__(self, role):
            self.role = role

        def lock_event(self, tx, event_id):
            if event_id != event or tx.session.info.get("joined"):
                return super().lock_event(tx, event_id)
            tx.session.info["joined"] = True
            tx.session.execute(text("SET LOCAL statement_timeout='20s'"))
            pids.add(tx.session.scalar(select(func.pg_backend_pid())))
            if self.role == first:
                row = super().lock_event(tx, event_id)
                barrier.wait()
                return row
            barrier.wait()
            return super().lock_event(tx, event_id)

    return Gate, pids


def assert_capacity(engine, event, expected):
    with Session(engine) as db:
        capacity = db.get_one(Event, event).capacity
        registered = db.scalar(
            select(func.count())
            .select_from(Participation)
            .filter_by(event_id=event, status="Registered")
        )
        assert registered == expected <= capacity


@pytest.mark.parametrize("count,repeat_user", [(5, False), (10, False), (5, True)])
@pytest.mark.parametrize("trial", range(3))
def test_TC_60_TC_27_last_seat_http(engine, setup_event, count, repeat_user, trial):
    service, event, users, _ = setup_event(count)
    before = snapshot(engine, event)
    gate, pids = lock_gate(event, count)
    service = replace(service, repo=gate("request"))
    if repeat_user:
        users = [users[0]] * count

    # FastAPI resolves included routers lazily. Build all route schemas serially
    # so concurrent requests race on seats, not Pydantic field initialization.
    apps = [read_app(service, user) for user in users]
    for app in apps:
        app.openapi()

    def register(app):
        with TestClient(app) as client:
            return client.post(f"/api/registrations/events/{event}")

    with ThreadPoolExecutor(count) as pool:
        responses = list(pool.map(register, apps))
    codes = [r.status_code for r in responses]
    assert len(pids) == count
    assert sorted(codes) == ([200] * count if repeat_user else [200] + [409] * (count - 1))
    if repeat_user:
        assert all(r.json() == responses[0].json() for r in responses)
    winner = users[codes.index(200)].user_id
    for response in responses:
        if response.status_code == 200:
            assert response.json()["status"] == "Registered"
            assert response.json()["remainingSeats"] == 0
        else:
            assert response.json()["error"]["code"] == "event_full"
    pairs, history, inbox = snapshot(engine, event)
    assert len(pairs) == 2 and pairs[:-1] == before[0]
    assert pairs[-1][:3] == (winner, "Registered", 1)
    assert history == before[1] + [(winner, 1, None, "Registered")]
    assert len(inbox) == 1 and inbox[0][:2] == (winner, "N1")
    assert_capacity(engine, event, 2)


@pytest.mark.parametrize("first", ["withdraw", "release"])
@pytest.mark.parametrize("trial", range(3))
def test_TC_65_TC_89_withdraw_vs_webhook(engine, setup_event, monkeypatch, first, trial):
    service, event, _, guest = queued(setup_event, 96)
    service.clock.set(before_start(72))
    gate, pids = lock_gate(event, 2, first)
    app = read_app(replace(service, repo=gate("withdraw")), guest)
    value = secrets.token_hex(32)
    monkeypatch.setenv("SCHEDULER_SECRET", value)
    with TestClient(app) as client, ThreadPoolExecutor(2) as pool:
        # Inject after startup so that the webhook and withdrawal race for the same pending row.
        app.state.release_task = PriorityReleaseTask(replace(service, repo=gate("release")))
        cancel = pool.submit(
            client.post,
            f"/api/registrations/events/{event}/cancel",
            json={"expectedCycle": 1},
        )
        tick = pool.submit(
            client.post,
            "/api/internal/registrations/release",
            headers={"X-Scheduler-Secret": value},
        )
        response = cancel.result(timeout=50)
        released = tick.result(timeout=50)
    assert len(pids) == 2
    assert released.status_code == 200
    assert released.json() == {"processed": int(first == "release")}
    if first == "withdraw":
        assert response.status_code == 200 and response.json()["status"] == "CancelledByUser"
        status, kind = "CancelledByUser", "N2"
    else:
        assert (
            response.status_code == 409
            and response.json()["error"]["code"] == "registration_closed"
        )
        status, kind = "Registered", "N1"
    pairs, history, inbox = snapshot(engine, event)
    assert len(pairs) == 2 and pairs[-1][:3] == (guest.user_id, status, 1)
    assert len(history) == 3 and history[-1] == (
        guest.user_id,
        2,
        "PendingConfirmation",
        status,
    )
    assert len(inbox) == 1 and inbox[0][:2] == (guest.user_id, kind)
    assert_capacity(engine, event, 1 if first == "withdraw" else 2)
