"""Real migrations, transactions and event locks; identity and notice adapters are test-only."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from datetime import timedelta
from threading import Barrier
from unittest.mock import Mock
from uuid import uuid4

import pytest
from sqlalchemy import Engine, func, insert, select, text
from sqlalchemy.orm import Session
from support import add_user, before_start, event_row
from test_auth_dependencies import clock as clock
from test_auth_dependencies import overrides as overrides

from app.core.clock import FixedClock
from app.core.database import build_session_factory
from app.core.store import SQLAlchemyStore, transaction
from app.models import (
    Event,
    Notification,
    NotificationMessage,
    Participation,
    ParticipationChange,
    User,
)
from app.models.identity import AccountStatus, EligibleStudent
from app.registrations.repository import RegistrationRepository
from app.registrations.service import (
    Account,
    PriorityReleaseTask,
    RegistrationError,
    RegistrationService,
)

NOW = before_start(72) - timedelta(seconds=1)


@dataclass(frozen=True)
class Caller:
    user_id: int


class Identity:
    def current_account(self, tx, principal):
        user = tx.session.get_one(User, principal.user_id)
        return Account(AccountStatus(user.status), user.mssv, user.organizer_enabled)


class Notices:
    def record_outcome(self, tx, outcome_key, recipients, notice):
        (recipient_id,) = recipients
        assert notice.subject.strip() and notice.body.strip() and notice.event_id
        msg = NotificationMessage(
            outcome_key=outcome_key,
            kind=notice.kind,
            event_id=notice.event_id,
            subject=notice.subject,
            body=notice.body,
        )
        tx.session.add(msg)
        tx.session.flush()
        tx.session.add(Notification(message_id=msg.id, recipient_id=recipient_id))
        tx.session.flush()


@pytest.fixture
def setup_event(engine: Engine):
    def seed(count=1, cutoff=72):
        tag = uuid4().hex
        with engine.begin() as db:
            owner = add_user(db, f"{tag}@example.com", organizer_enabled=True)
            event_id = db.scalar(
                insert(Event)
                .values(
                    **event_row(
                        owner, status="Published", capacity=2, cutoff_at=before_start(cutoff)
                    )
                )
                .returning(Event.id)
            )
            users = []
            for i in range(count + 1):
                code = f"{tag}{i}"
                db.execute(insert(EligibleStudent).values(mssv=code))
                users.append(Caller(add_user(db, f"{code}@example.com", mssv=code)))
            guest = Caller(add_user(db, f"g{tag}@example.com"))
            pair = db.scalar(
                insert(Participation)
                .values(
                    user_id=users.pop().user_id,
                    event_id=event_id,
                    status="Registered",
                    cycle_no=1,
                    requested_at=before_start(100),
                    changed_at=before_start(100),
                )
                .returning(Participation.id)
            )
            db.execute(
                insert(ParticipationChange).values(
                    participation_id=pair,
                    cycle_no=1,
                    change_no=1,
                    to_status="Registered",
                    occurred_at=before_start(100),
                )
            )
        service = RegistrationService(
            SQLAlchemyStore(build_session_factory(engine)),
            RegistrationRepository(),
            Identity(),
            Notices(),
            Mock(),
            FixedClock(NOW),
        )
        return service, event_id, users, guest

    return seed


def snapshot(engine, event):
    with Session(engine) as db:
        pairs = db.execute(
            select(
                Participation.user_id,
                Participation.status,
                Participation.cycle_no,
                Participation.requested_at,
                Participation.changed_at,
            )
            .where(Participation.event_id == event)
            .order_by(Participation.id)
        ).all()
        changes = db.execute(
            select(
                Participation.user_id,
                ParticipationChange.change_no,
                ParticipationChange.from_status,
                ParticipationChange.to_status,
            )
            .join(ParticipationChange)
            .where(Participation.event_id == event)
            .order_by(ParticipationChange.id)
        ).all()
        notices = db.execute(
            select(
                Notification.recipient_id, NotificationMessage.kind, NotificationMessage.outcome_key
            )
            .join(NotificationMessage)
            .where(NotificationMessage.event_id == event)
        ).all()
        return pairs, changes, notices


def test_TC_24_A_TC_27_registered_replay(engine, setup_event):
    service, event, [student], guest = setup_event()
    result = service.request_participation(student, event)
    assert result.status == "Registered" and result.remaining_seats == 0
    saved = snapshot(engine, event)
    pairs, changes, notices = saved
    assert len(pairs) == len(changes) == 2
    assert pairs[-1] == (student.user_id, "Registered", 1, NOW, NOW)
    assert changes[-1] == (student.user_id, 1, None, "Registered")
    assert len(notices) == 1 and notices[0][:2] == (student.user_id, "N1")
    assert service.request_participation(student, event) == result
    with pytest.raises(RegistrationError, match="Event Full"):
        service.request_participation(guest, event)
    assert snapshot(engine, event) == saved


def test_TC_24_B_pending_does_not_reserve(engine, setup_event):
    service, event, [student], guest = setup_event()
    service.clock.set(before_start(240))
    result = service.request_participation(guest, event)
    assert result.status == "PendingConfirmation" and result.remaining_seats == 1
    pairs, changes, notices = snapshot(engine, event)
    assert changes[-1] == (guest.user_id, 1, None, "PendingConfirmation") and not notices
    assert service.request_participation(guest, event) == result
    service.clock.set(NOW)
    assert service.request_participation(student, event).remaining_seats == 0
    after, history, inbox = snapshot(engine, event)
    assert after[:-1] == pairs and history[:-1] == changes
    assert len(inbox) == 1 and inbox[0][:2] == (student.user_id, "N1")


def test_TC_95_A_rollback(engine, setup_event):
    service, event, [student], _ = setup_event()
    before = snapshot(engine, event)
    calls = []

    class Fault(Notices):
        def record_outcome(self, tx, **kwargs):
            super().record_outcome(tx, **kwargs)
            calls.append(
                tx.session.scalar(
                    select(func.count())
                    .select_from(ParticipationChange)
                    .join(Participation)
                    .where(Participation.event_id == event)
                )
            )
            raise RuntimeError("injected fault")

    with pytest.raises(RuntimeError, match="injected fault"):
        replace(service, notifications=Fault()).request_participation(student, event)
    assert calls == [2] and snapshot(engine, event) == before


@pytest.mark.parametrize("count", [2] + [5, 10] * 20)
def test_TC_27_TC_60_race(engine, setup_event, count):
    service, event, users, _guest = setup_event(count)
    before = snapshot(engine, event)
    barrier = Barrier(count, timeout=20)
    pids = set()

    class RaceRepository(RegistrationRepository):
        def lock_event(self, tx, event_id):
            tx.session.execute(text("SET LOCAL statement_timeout='15s'"))
            pids.add(tx.session.scalar(select(func.pg_backend_pid())))
            barrier.wait()
            return super().lock_event(tx, event_id)

    target = replace(service, repo=RaceRepository())

    def register(user):
        try:
            return target.request_participation(user, event).status
        except RegistrationError as exc:
            return str(exc)

    if count == 2:
        users = [users[0]] * 2
    with ThreadPoolExecutor(count) as workers:
        outcomes = list(workers.map(register, users))
    assert len(pids) == count
    assert outcomes.count("Registered") == (2 if count == 2 else 1)
    assert outcomes.count("Event Full") == (0 if count == 2 else count - 1)
    winner = users[outcomes.index("Registered")].user_id
    pairs, changes, notices = snapshot(engine, event)
    assert pairs[:-1] == before[0] and len(pairs) == 2
    assert pairs[-1] == (winner, "Registered", 1, NOW, NOW)
    assert changes == before[1] + [(winner, 1, None, "Registered")]
    assert len(notices) == 1 and notices[0][:2] == (winner, "N1")


@pytest.mark.parametrize("previous", ["CancelledByUser", "RejectedFull"])
def test_TC_31_new_cycle_preserves_change_numbers(engine, setup_event, previous):
    service, event, [student], _ = setup_event()
    initial = "Registered" if previous == "CancelledByUser" else "PendingConfirmation"
    with Session(engine) as db, db.begin():
        pair = Participation(
            user_id=student.user_id,
            event_id=event,
            status=previous,
            cycle_no=1,
            requested_at=before_start(120),
            changed_at=before_start(110),
        )
        db.add(pair)
        db.flush()
        for number, old, new in [(1, None, initial), (2, initial, previous)]:
            db.add(
                ParticipationChange(
                    participation_id=pair.id,
                    cycle_no=1,
                    change_no=number,
                    from_status=old,
                    to_status=new,
                    occurred_at=before_start(130 - 10 * number),
                )
            )
        pair_id = pair.id
    before = snapshot(engine, event)
    result = service.request_participation(student, event)
    assert result.cycle_no == 2 and result.remaining_seats == 0
    pairs, changes, inbox = snapshot(engine, event)
    assert len(pairs) == 2 and pairs[-1] == (student.user_id, "Registered", 2, NOW, NOW)
    assert changes == before[1] + [(student.user_id, 3, previous, "Registered")]
    assert inbox == [(student.user_id, "N1", f"participation:{pair_id}:2:3:N1")]


@pytest.mark.parametrize("seconds", [0, 1])
def test_TC_58_cutoff_no_writes(engine, setup_event, seconds):
    service, event, [student], _ = setup_event()
    before = snapshot(engine, event)
    service.clock.set(before_start(72) + timedelta(seconds=seconds))
    with pytest.raises(RegistrationError, match="Registration Closed"):
        service.request_participation(student, event)
    assert snapshot(engine, event) == before


def test_TC_64_release_interruption_keeps_pending(engine, setup_event):
    service, event, _, guest = setup_event(cutoff=48)
    service.clock.set(before_start(72))
    service.release.process_due.side_effect = RuntimeError("tick interrupted")
    with pytest.raises(RuntimeError, match="tick interrupted"):
        service.request_participation(guest, event)
    pairs, changes, inbox = snapshot(engine, event)
    assert pairs[-1][:3] == (guest.user_id, "PendingConfirmation", 1)
    assert changes[-1] == (guest.user_id, 1, None, "PendingConfirmation")
    assert not inbox


def cancel_as_events(service, event, tx):
    # Stand in for the Events repository until #109 is wired on both sides.
    row = service.repo.lock_event(tx, event)
    row.status = "Cancelled"
    row.cancellation_reason = "Venue unavailable"
    row.cancelled_at = service.clock.now()
    row.version += 1
    return service.cancel_for_event(tx, event)


def test_TC_106_shared_cancel(engine, setup_event):

    service, event, [student], guest = setup_event()
    service.request_participation(guest, event)
    before = snapshot(engine, event)
    with pytest.raises(RegistrationError), transaction(service.store) as tx:
        service.cancel_for_event(tx, event)
    with pytest.raises(RuntimeError, match="N4 fault"), transaction(service.store) as tx:
        cancel_as_events(service, event, tx)
        raise RuntimeError("N4 fault")
    assert snapshot(engine, event) == before
    with transaction(service.store) as tx:
        ids = cancel_as_events(service, event, tx)
        assert ids == [p[0] for p in before[0]]
        assert service.cancel_for_event(tx, event) == []
    saved = snapshot(engine, event)
    assert [p[1] for p in saved[0]] == ["CancelledByOrganizer"] * 2
    assert [p[2:4] for p in before[0]] == [p[2:4] for p in saved[0]]
    assert saved[1] == before[1] + [(p[0], 2, p[1], "CancelledByOrganizer") for p in before[0]]
    assert not saved[2]
    for caller in [student, guest, Caller(ids[0])]:
        with pytest.raises(RegistrationError, match="Event Cancelled"):
            service.request_participation(caller, event)
    assert snapshot(engine, event) == saved


def test_TC_29_TC_31_TC_66_cancel_replay_and_stale(engine, setup_event):
    service, event, [student], _ = setup_event()
    service.request_participation(student, event)
    first = service.cancel_participation(student, event, 1)
    assert first.status == "CancelledByUser" and first.remaining_seats == 1
    assert service.cancel_participation(student, event, 1) == first
    service.clock.advance(timedelta(milliseconds=500))
    new = service.request_participation(student, event)
    assert new.cycle_no == 2 and new.remaining_seats == 0 and new.requested_at > first.requested_at
    before = snapshot(engine, event)
    with pytest.raises(RegistrationError, match="Stale cycle"):
        service.cancel_participation(student, event, 1)
    assert snapshot(engine, event) == before
    assert [c[1:] for c in before[1][1:]] == [
        (1, None, "Registered"),
        (2, "Registered", "CancelledByUser"),
        (3, "CancelledByUser", "Registered"),
    ]
    assert sorted(n[1] for n in before[2]) == ["N1", "N1", "N2"]
    assert len({n[2] for n in before[2]}) == 3


@pytest.mark.parametrize("offset", [-1, 0, 1])
def test_TC_30_TC_67_cancel_cutoff(engine, setup_event, offset):
    service, event, [student], _ = setup_event()
    service.clock.set(before_start(96))
    service.request_participation(student, event)
    before = snapshot(engine, event)
    service.clock.set(before_start(72) + timedelta(seconds=offset))
    if offset < 0:
        result = service.cancel_participation(student, event, 1)
        assert result.remaining_seats == 1 and result.requested_at == before_start(96)
        assert result.changed_at == NOW
    else:
        with pytest.raises(RegistrationError, match="Registration Closed"):
            service.cancel_participation(student, event, 1)
        assert snapshot(engine, event) == before


@pytest.mark.parametrize("offset", [-1, 0, 1])
def test_TC_29_TC_30_pending_withdrawal(engine, setup_event, offset):
    service, event, _, guest = setup_event(cutoff=96)
    service.clock.set(before_start(100))
    pending = service.request_participation(guest, event)
    service.clock.set(before_start(96) + timedelta(seconds=offset))
    result = service.cancel_participation(guest, event, 1)
    assert result.remaining_seats == pending.remaining_seats == 1
    assert result.status == "CancelledByUser"
    _, history, notices = snapshot(engine, event)
    assert history[-1] == (guest.user_id, 2, "PendingConfirmation", "CancelledByUser")
    assert [n[:2] for n in notices] == [(guest.user_id, "N2")]


def test_TC_107_owned_pair_only(engine, setup_event):
    from pydantic import ValidationError

    from app.registrations.schemas import CancellationRequest

    service, event, [student], guest = setup_event()
    service.request_participation(student, event)
    before = snapshot(engine, event)
    with pytest.raises(RegistrationError, match="Participation unavailable"):
        service.cancel_participation(guest, event, 1)
    assert snapshot(engine, event) == before
    assert CancellationRequest(expectedCycle=1).expected_cycle == 1
    for data in (
        {"userId": student.user_id, "expectedCycle": 1},
        {"expectedCycle": True},
        {"expectedCycle": 0},
    ):
        with pytest.raises(ValidationError):
            CancellationRequest.model_validate(data)


def test_TC_95_B_rollback(engine, setup_event):
    service, event, [student], _ = setup_event()
    service.request_participation(student, event)
    before = snapshot(engine, event)
    calls = []

    class Fault(Notices):
        def record_outcome(self, tx, **kwargs):
            super().record_outcome(tx, **kwargs)
            calls.append(
                tx.session.scalar(
                    select(NotificationMessage.kind).where(
                        NotificationMessage.outcome_key == kwargs["outcome_key"]
                    )
                )
            )
            raise RuntimeError("N2 fault")

    with pytest.raises(RuntimeError, match="N2 fault"):
        replace(service, notifications=Fault()).cancel_participation(student, event, 1)
    assert calls == ["N2"] and snapshot(engine, event) == before


def test_TC_107_cancel_http(engine, setup_event, overrides):
    from fastapi.testclient import TestClient

    from app.main import create_app
    from app.registrations.router import current_principal, registration_service

    service, event, [student], guest = setup_event()
    service.request_participation(student, event)
    app = create_app()
    url = f"/api/registrations/events/{event}/cancel"
    body = {"expectedCycle": 1}
    app.dependency_overrides.update(overrides)
    with TestClient(app) as client:
        assert client.post(url, json=body).status_code == 401
        app.dependency_overrides[registration_service] = lambda: service
        app.dependency_overrides[current_principal] = lambda: guest
        before = snapshot(engine, event)
        assert client.post(url, json=body).status_code == 404
        assert client.post(url, json={**body, "userId": student.user_id}).status_code == 422
        assert snapshot(engine, event) == before
        app.dependency_overrides[current_principal] = lambda: student
        assert client.post(url, json={"expectedCycle": 2}).status_code == 409
        response = client.post(url, json=body)
        assert response.status_code == 200
        assert response.json()["remainingSeats"] == 1


def another_guest(engine):
    with engine.begin() as connection:
        return Caller(add_user(connection, f"{uuid4().hex}@example.com"))


def queued(setup_event, cutoff=72):
    service, event, students, guest = setup_event(cutoff=cutoff)
    service = replace(service, release=None)
    service.clock.set(before_start(120))
    service.request_participation(guest, event)
    return service, event, students, guest


@pytest.mark.parametrize("tie", [True, False])
def test_TC_25_TC_62_fifo(engine, setup_event, tie):
    service, event, _, guest = queued(setup_event)
    other = another_guest(engine)
    if not tie:
        # Insert an older request second to distinguish requested_at from id ordering.
        service.clock.set(before_start(121))
    service.request_participation(other, event)
    before = snapshot(engine, event)
    service.clock.set(before_start(72))
    outcomes = service.process_due(event)
    assert [o.status for o in outcomes] == ["Registered", "RejectedFull"]
    first, last = (guest, other) if tie else (other, guest)
    saved = snapshot(engine, event)
    pairs, history, inbox = saved
    assert sum(p[1] == "Registered" for p in pairs) == 2
    assert [p[2:4] for p in pairs] == [p[2:4] for p in before[0]]
    assert history[-2:] == [
        (first.user_id, 2, "PendingConfirmation", "Registered"),
        (last.user_id, 2, "PendingConfirmation", "RejectedFull"),
    ]
    assert sorted(n[:2] for n in inbox) == sorted(
        [(first.user_id, "N1"), (last.user_id, "PendingFullFailure")]
    )
    assert not service.process_due(event) and snapshot(engine, event) == saved


@pytest.mark.parametrize("offset", [-1, 0, 1])
def test_TC_59_TC_63_due_after_cutoff(engine, setup_event, offset):
    service, event, [student], guest = queued(setup_event, 96)
    before = snapshot(engine, event)
    service.clock.set(before_start(72) + timedelta(seconds=offset))
    with pytest.raises(RegistrationError, match="Registration Closed"):
        service.request_participation(student, event)
    results = service.process_due(event)
    if offset < 0:
        assert results == [] and snapshot(engine, event) == before
    else:
        assert len(results) == 1 and results[0].remaining_seats == 0
        assert snapshot(engine, event)[2][0][:2] == (guest.user_id, "N1")


def test_TC_64_post_release_joins_fifo(engine, setup_event):
    service, event, _, guest = queued(setup_event, 48)
    newcomer = another_guest(engine)
    service.clock.set(before_start(71))
    outcome = service.request_participation(newcomer, event)
    assert outcome.status == "RejectedFull"
    assert [p[:2] for p in snapshot(engine, event)[0][1:]] == [
        (guest.user_id, "Registered"),
        (newcomer.user_id, "RejectedFull"),
    ]


@pytest.mark.parametrize("available", [False, True])
def test_TC_26_TC_115_release_wiring(engine, setup_event, monkeypatch, available):
    from fastapi.testclient import TestClient
    from identity_support import tokens_for

    from app.main import create_app
    from app.registrations import router

    service, event, _, guest = queued(setup_event, 96)
    service.clock.set(before_start(71))
    before = snapshot(engine, event)
    monkeypatch.setattr(
        router, "get_registration_notifications", lambda: Notices() if available else None
    )
    monkeypatch.setattr(router, "get_store", lambda: service.store)
    monkeypatch.setattr(router, "get_clock", lambda: service.clock)
    monkeypatch.setattr(router, "get_token_service", tokens_for)
    value = uuid4().hex
    monkeypatch.setenv("SCHEDULER_SECRET", value)
    headers = {"X-Scheduler-Secret": value}
    url = "/api/internal/registrations/release"
    app = create_app()
    with TestClient(app) as client:
        assert client.post(url).status_code == 403
        if not available:
            assert client.post(url, headers=headers).status_code == 503
            assert snapshot(engine, event) == before
            return
        assert snapshot(engine, event)[2][0][:2] == (guest.user_id, "N1")
        _, second, _, other = queued(setup_event, 96)
        assert client.post(url, headers=headers).json() == {"processed": 1}
        after = snapshot(engine, second)
        assert after[2][0][:2] == (other.user_id, "N1")
        assert client.post(url, headers=headers).json() == {"processed": 0}
        assert snapshot(engine, second) == after
    assert app.state.release_task is None


def test_TC_26_TC_115_startup_and_webhook(engine, setup_event, monkeypatch):
    from fastapi.testclient import TestClient

    from app.main import create_app

    service, event, _, guest = queued(setup_event, 96)
    service.clock.set(before_start(71))
    task = PriorityReleaseTask(service)
    with TestClient(create_app(release_task=task)) as client:
        assert snapshot(engine, event)[2][0][:2] == (guest.user_id, "N1")
        _, second, _, other = queued(setup_event, 96)
        url = "/api/internal/registrations/release"
        before = snapshot(engine, second)
        monkeypatch.delenv("SCHEDULER_SECRET", raising=False)
        assert client.post(url).status_code == 503
        value = uuid4().hex
        monkeypatch.setenv("SCHEDULER_SECRET", value)
        assert client.post(url).status_code == 403
        assert client.post(url, headers={"X-Scheduler-Secret": "invalid"}).status_code == 403
        assert snapshot(engine, second) == before
        headers = {"X-Scheduler-Secret": value}
        assert client.post(url, headers=headers).json() == {"processed": 1}
        assert client.post(url, headers=headers).json() == {"processed": 0}
        assert snapshot(engine, second)[2][0][:2] == (other.user_id, "N1")


def test_TC_106_cancelled_tick(engine, setup_event):
    service, event, _, guest = queued(setup_event)
    with transaction(service.store) as tx:
        cancel_as_events(service, event, tx)
    before = snapshot(engine, event)
    service.clock.set(before_start(72))
    assert not service.process_due(event)
    assert snapshot(engine, event) == before
    with Session(engine) as db, db.begin():
        row = db.scalar(
            select(Participation).where(
                Participation.event_id == event, Participation.user_id == guest.user_id
            )
        )
        row.status = "PendingConfirmation"
    assert not service.process_due(event)
    pairs, _, inbox = snapshot(engine, event)
    assert all(p[1] != "Registered" for p in pairs) and not inbox


@pytest.mark.parametrize("op", ["tick", "withdraw", "cancel", "capacity"])
def test_TC_65_TC_89_concurrent_operations(engine, setup_event, op):
    service, event, _, guest = queued(setup_event, 96)
    service.clock.set(before_start(72))
    barrier = Barrier(2, timeout=15)
    pids = set()

    class RacingRepo(RegistrationRepository):
        def lock_event(self, tx, event_id):
            if not tx.session.info.get("joined"):
                tx.session.info["joined"] = True
                tx.session.execute(text("SET LOCAL statement_timeout='15s'"))
                pids.add(tx.session.scalar(select(func.pg_backend_pid())))
                barrier.wait()
            return super().lock_event(tx, event_id)

    service = replace(service, repo=RacingRepo())

    def other():
        if op == "tick":
            return service.process_due(event)
        if op == "withdraw":
            try:
                return service.cancel_participation(guest, event, 1).status
            except RegistrationError as error:
                return str(error)
        with transaction(service.store) as tx:
            if op == "cancel":
                return cancel_as_events(service, event, tx)
            # Model only the final capacity recheck pending the Events review repository.
            row = service.repo.lock_event(tx, event)
            if service.repo.registered(tx, event) > 1:
                return "blocked"
            row.capacity = 1
            return "applied"

    with ThreadPoolExecutor(2) as pool:
        release = pool.submit(service.process_due, event)
        result = pool.submit(other).result()
        released = release.result()
    assert len(pids) == 2
    pairs, changes, inbox = snapshot(engine, event)
    with Session(engine) as db:
        capacity = db.get_one(Event, event).capacity
    assert sum(p[1] == "Registered" for p in pairs) <= capacity
    assert len(pairs) == 2
    assert len(set(n[2] for n in inbox)) == len(inbox)
    assert all(n[0] == guest.user_id for n in inbox)
    if op == "cancel":
        assert all(p[1] == "CancelledByOrganizer" for p in pairs)
        assert len(result) == 2 and len(changes) == 4 + len(released)
        assert [n[1] for n in inbox] == (["N1"] if released else [])
        return
    assert len(changes) == 3
    if op == "tick":
        assert len(result) + len(released) == 1
    if op == "withdraw":
        assert result == ("Registration Closed" if released else "CancelledByUser")
    if op == "capacity":
        assert result == ("applied" if capacity == 1 else "blocked")
    expected = ("Registered", "N1")
    if capacity == 1:
        expected = ("RejectedFull", "PendingFullFailure")
    if op == "withdraw" and not released:
        expected = ("CancelledByUser", "N2")
    assert len(inbox) == 1 and (pairs[-1][1], inbox[0][1]) == expected
    assert changes[-1] == (guest.user_id, 2, "PendingConfirmation", expected[0])


def test_release_failure_rolls_back_batch_and_retries(engine, setup_event):
    service, event, _, guest = queued(setup_event)
    other = another_guest(engine)
    service.request_participation(other, event)
    service.clock.set(before_start(72))
    baseline = snapshot(engine, event)

    class FailSecond(Notices):
        def record_outcome(self, tx, **kwargs):
            super().record_outcome(tx, **kwargs)
            if kwargs["recipients"] == {other.user_id}:
                raise RuntimeError("notice failure")

    with pytest.raises(RuntimeError, match="notice failure"):
        replace(service, notifications=FailSecond()).process_due(event)
    assert snapshot(engine, event) == baseline
    assert len(service.process_due(event)) == 2
    assert not service.process_due(event)
    assert [p[:2] for p in snapshot(engine, event)[0][1:]] == [
        (guest.user_id, "Registered"),
        (other.user_id, "RejectedFull"),
    ]


def test_TC_106_cancel_preserves_terminal_pairs(engine, setup_event):
    service, event, [student], guest = setup_event()
    service.request_participation(student, event)
    service.cancel_participation(student, event, 1)
    service.request_participation(guest, event)
    before = snapshot(engine, event)
    with transaction(service.store) as tx:
        assert cancel_as_events(service, event, tx) == [before[0][0][0], guest.user_id]
    pairs, history, inbox = snapshot(engine, event)
    assert pairs[1] == before[0][1]
    assert all(c[0] != student.user_id for c in history[len(before[1]) :])
    assert inbox == before[2]


def test_release_rechecks_rescheduled_start(engine, setup_event):
    service, event, _, guest = queued(setup_event)
    service.clock.set(before_start(72))
    with transaction(service.store) as tx:
        assert event in service.repo.due_events(tx, service.clock.now() + timedelta(hours=72))
        row = service.repo.lock_event(tx, event)
        row.starts_at += timedelta(hours=24)
        row.ends_at += timedelta(hours=24)
        row.version += 1
    assert not service.process_due(event)
    assert snapshot(engine, event)[0][-1][:2] == (guest.user_id, "PendingConfirmation")
    service.clock.advance(timedelta(hours=24))
    assert len(service.process_due(event)) == 1


class _NoopReleaseTask:
    def tick(self) -> int:
        return 0


def read_app(service, caller):
    from app.core.errors import UnauthorizedError
    from app.main import create_app
    from app.registrations.router import current_principal, registration_service

    app = create_app(release_task=_NoopReleaseTask())  # type: ignore[arg-type]

    def principal():
        if caller is None:
            raise UnauthorizedError("Sign in required")
        return caller

    app.dependency_overrides[current_principal] = principal
    app.dependency_overrides[registration_service] = lambda: service
    return app


def seed_pair(db, actor, event, states):
    cycle = 0
    previous = None
    pair = Participation(user_id=actor, event_id=event)
    changes = []
    for i, state in enumerate(states, 1):
        now = before_start(130 - i)
        if previous in (None, "CancelledByUser", "RejectedFull"):
            cycle += 1
            pair.requested_at = now
        pair.changed_at = now
        pair.cycle_no = cycle
        pair.status = state
        changes.append(
            ParticipationChange(
                cycle_no=cycle, change_no=i, from_status=previous, to_status=state, occurred_at=now
            )
        )
        previous = state
    db.add(pair)
    db.flush()
    for change in changes:
        change.participation_id = pair.id
        db.add(change)


@pytest.fixture
def roster(engine, setup_event):
    service, _, [student], guest = setup_event()
    tag = uuid4().hex
    with engine.begin() as db:
        owner = add_user(db, f"owner{tag}@example.com", organizer_enabled=True)
        other = add_user(db, f"other{tag}@example.com", organizer_enabled=True)
        event = db.scalar(
            insert(Event)
            .values(**event_row(owner, status="Published", capacity=5))
            .returning(Event.id)
        )
        inputs = [
            ("STU-01", ["Registered"]),
            ("STU-04", ["Registered", "CancelledByUser", "Registered"]),
            ("USR-01", ["PendingConfirmation"]),
            ("STU-02", ["Registered", "CancelledByUser"]),
            ("USR-02", ["PendingConfirmation", "RejectedFull"]),
        ]
        with Session(db) as session, session.begin():
            for name, states in inputs:
                code = tag + name if name.startswith("STU") else None
                if code:
                    db.execute(insert(EligibleStudent).values(mssv=code))
                actor = add_user(
                    db, f"{name.lower()}{tag}@example.com", full_name=f"Test {name}", mssv=code
                )
                seed_pair(session, actor, event, states)
    return service, event, Caller(owner), Caller(other), student, guest, tag


def test_TC_33_TC_34_TC_35_roster(roster):
    from fastapi.testclient import TestClient

    service, event, owner, _, _, _, tag = roster
    url = f"/api/registrations/events/{event}/registrants"
    with TestClient(read_app(service, owner)) as client:
        data = client.get(url).json()
        assert data["summary"] == dict(
            capacity=5,
            registered=2,
            pending=1,
            cancelledByUser=1,
            cancelledByOrganizer=0,
            rejectedFull=1,
        )
        assert data["total"] == len(data["items"]) == 5
        assert data["items"][0]["fullName"] == "Test STU-04"
        assert data["items"][0]["email"] == f"stu-04{tag}@example.com"
        assert data["items"][0]["requestedAt"] == data["items"][0]["changedAt"]
        for query in ("Test STU-04", tag + "STU-04"):
            selected = client.get(url, params={"q": query, "status": "Registered"}).json()
            assert selected["items"] == data["items"][:1]
            assert selected["total"] == 1
        pending = client.get(url, params={"status": "PendingConfirmation"}).json()
        assert pending["total"] == 1 and pending["items"][0]["mssv"] is None
        for params in (
            {"q": "Test STU-04", "status": "RejectedFull"},
            {"page": 2},
            {"q": "missing"},
        ):
            result = client.get(url, params=params).json()
            assert result["items"] == [] and result["summary"] == data["summary"]
            assert result["total"] == (5 if "page" in params else 0)
        assert client.get(url, params={"page": 0}).status_code == 422


def test_TC_37_roster_owner_only(engine, roster):
    from fastapi.testclient import TestClient

    service, event, owner, other, student, guest, _ = roster
    url = f"/api/registrations/events/{event}/registrants"
    for who in (other, student, guest, None):
        with TestClient(read_app(service, who)) as client:
            response = client.get(url)
            assert response.status_code == (401 if who is None else 403)
            assert "items" not in response.json()
    with Session(engine) as db, db.begin():
        db.get_one(User, owner.user_id).organizer_enabled = False
    with TestClient(read_app(service, owner)) as client:
        assert client.get(url).status_code == 403


def test_TC_36_TC_37_own_history(engine, setup_event):
    from fastapi.testclient import TestClient

    service, event, [other, organizer, empty], student = setup_event(3)
    url = "/api/registrations/me"
    with Session(engine) as db, db.begin():
        db.get_one(User, organizer.user_id).organizer_enabled = True
        owner = db.get_one(Event, event).owner_id
        seed_pair(db, student.user_id, event, ["PendingConfirmation"])
        seed_pair(db, other.user_id, event, ["Registered"])
    with TestClient(read_app(service, student)) as client:
        assert client.get(url).status_code == 403
        # MSSV granted after the original pending request.
        code = uuid4().hex
        with Session(engine) as db, db.begin():
            db.add(EligibleStudent(mssv=code))
            db.flush()
            db.get_one(User, student.user_id).mssv = code
            for name, states in [
                ("A", ["Registered"]),
                ("B", ["Registered", "CancelledByUser"]),
                ("C", ["Registered", "CancelledByOrganizer"]),
            ]:
                row = Event(**event_row(owner, title=name, status="Published"))
                if name == "C":
                    row.status = "Cancelled"
                    row.cancellation_reason = "Venue unavailable"
                    row.cancelled_at = before_start(128)
                db.add(row)
                db.flush()
                seed_pair(db, student.user_id, row.id, states)
                if name == "A":
                    seed_pair(db, organizer.user_id, row.id, ["Registered"])
        data = client.get(url).json()
        assert data["total"] == len(data["items"]) == 4
        items = {item["title"]: item for item in data["items"]}
        assert items["T"]["status"] == "PendingConfirmation"
        assert items["A"]["status"] == "Registered"
        assert items["B"]["status"] == "CancelledByUser"
        cancelled = items["C"]
        assert cancelled["eventStatus"] == "Cancelled"
        assert cancelled["cancellationReason"] == "Venue unavailable"
        assert cancelled["cancelledAt"] == cancelled["changedAt"]
        assert [c["changeNo"] for c in cancelled["history"]] == [1, 2]
        assert cancelled["history"][1]["toStatus"] == "CancelledByOrganizer"
        assert cancelled["history"][0]["occurredAt"] == cancelled["requestedAt"]
        assert client.get(url, params={"page": 2}).json()["items"] == []
        with Session(engine) as db, db.begin():
            db.get_one(User, student.user_id).status = "Disabled"
        assert client.get(url).status_code == 403
    for caller, titles in [(other, ["T"]), (organizer, ["A"]), (empty, [])]:
        with TestClient(read_app(service, caller)) as client:
            response = client.get(url, params={"userId": student.user_id})
            assert response.status_code == 200
            assert [item["title"] for item in response.json()["items"]] == titles
    with TestClient(read_app(service, None)) as client:
        assert client.get(url).status_code == 401


def test_TC_36_history_pages_keep_whole_cycles(engine, setup_event):
    service, event, [student], _ = setup_event()
    with Session(engine) as db, db.begin():
        owner = db.get_one(Event, event).owner_id
        for i in range(11):
            row = Event(**event_row(owner, title=f"History {i}", status="Published"))
            db.add(row)
            db.flush()
            seed_pair(db, student.user_id, row.id, ["Registered", "CancelledByUser", "Registered"])
    first = service.my_registrations(student)
    last = service.my_registrations(student, page=2)
    assert first.total == last.total == 11
    assert len(first.items) == 10 and len(last.items) == 1
    items = first.items + last.items
    assert len({item.event_id for item in items}) == 11
    for item in items:
        assert [(c.cycle_no, c.change_no) for c in item.history] == [(1, 1), (1, 2), (2, 3)]


def test_TC_24_TC_27_TC_61_register_http(engine, setup_event):
    from fastapi.testclient import TestClient

    service, event, [student, other], guest = setup_event(2)
    url = f"/api/registrations/events/{event}"
    with TestClient(read_app(service, guest)) as client:
        pending = client.post(url)
        assert pending.status_code == 200
        assert pending.json()["status"] == "PendingConfirmation"
        assert pending.json()["remainingSeats"] == 1
    with TestClient(read_app(service, student)) as client:
        accepted = client.post(url, json={})
        assert accepted.status_code == 200
        data = accepted.json()
        assert data["eventId"] == event and data["cycleNo"] == 1
        assert data["status"] == "Registered" and data["remainingSeats"] == 0
        assert data["requestedAt"] == data["changedAt"]
        saved = snapshot(engine, event)
        assert client.post(url).json() == data
        assert snapshot(engine, event) == saved
    with TestClient(read_app(service, guest)) as client:
        assert client.post(url).json()["status"] == "PendingConfirmation"
    with TestClient(read_app(service, other)) as client:
        refused = client.post(url)
        assert refused.status_code == 409 and refused.json()["error"]["code"] == "event_full"
    assert snapshot(engine, event) == saved


def test_TC_28_TC_58_register_errors_http(engine, setup_event, overrides):
    from fastapi.testclient import TestClient

    from app.main import create_app

    service, event, [student], _ = setup_event()
    url = f"/api/registrations/events/{event}"
    before = snapshot(engine, event)
    app = create_app()
    app.dependency_overrides.update(overrides)
    with TestClient(app) as client:
        assert client.post(url).status_code == 401
    with TestClient(read_app(service, None)) as client:
        assert client.post(url).status_code == 401
    with TestClient(read_app(service, student)) as client:
        operation = client.get("/openapi.json").json()["paths"][
            "/api/registrations/events/{eventId}"
        ]["post"]
        assert {"200", "401", "403", "404", "409", "422", "503"} <= set(operation["responses"])
        assert operation["responses"]["200"]["content"]["application/json"]["schema"][
            "$ref"
        ].endswith("/ParticipationOutcome")
        for invalid in [0, -1, 2**63, "bad"]:
            assert client.post(f"/api/registrations/events/{invalid}").status_code == 422
        assert client.post(url, json={"userId": student.user_id}).status_code == 422
        assert client.post(f"/api/registrations/events/{2**63 - 1}").status_code == 404
        service.clock.set(before_start(72))
        closed = client.post(url)
        assert closed.status_code == 409 and closed.json()["error"]["code"] == "registration_closed"
        with Session(engine) as db, db.begin():
            db.get_one(User, student.user_id).status = "Disabled"
        assert client.post(url).status_code == 403
        with Session(engine) as db, db.begin():
            db.get_one(User, student.user_id).status = "Active"
            row = db.get_one(Event, event)
            row.status = "Cancelled"
            row.cancelled_at = before_start(73)
            row.cancellation_reason = "Venue unavailable"
        cancelled = client.post(url)
        assert (
            cancelled.status_code == 409 and cancelled.json()["error"]["code"] == "event_cancelled"
        )
    assert snapshot(engine, event) == before


def test_TC_06_disabled_account_cannot_replay_or_cancel(engine, setup_event):
    from fastapi.testclient import TestClient

    service, event, [student], _ = setup_event()
    url = f"/api/registrations/events/{event}"
    with TestClient(read_app(service, student)) as client:
        assert client.post(url).status_code == 200
        saved = snapshot(engine, event)
        with Session(engine) as db, db.begin():
            db.get_one(User, student.user_id).status = AccountStatus.DISABLED
        assert client.post(url).status_code == 403
        assert client.post(url + "/cancel", json={"expectedCycle": 1}).status_code == 403
        assert snapshot(engine, event) == saved
        with Session(engine) as db, db.begin():
            db.get_one(User, student.user_id).status = AccountStatus.ACTIVE
        assert client.post(url + "/cancel", json={"expectedCycle": 1}).status_code == 200


def test_TC_06_TC_24_recheck_mssv_between_requests(engine, setup_event):
    from fastapi.testclient import TestClient

    service, event, _, guest = setup_event()
    second = setup_event()[1]
    service.clock.set(before_start(120))
    with TestClient(read_app(service, guest)) as client:
        url = "/api/registrations/events/"
        assert client.post(url + str(event)).json()["status"] == "PendingConfirmation"
        saved = snapshot(engine, event)
        with Session(engine) as db, db.begin():
            code = uuid4().hex
            db.add(EligibleStudent(mssv=code))
            db.flush()
            db.get_one(User, guest.user_id).mssv = code
        assert client.get("/api/registrations/me").status_code == 200
        assert client.post(url + str(second)).json()["status"] == "Registered"
        assert snapshot(engine, event) == saved
        with Session(engine) as db, db.begin():
            db.get_one(User, guest.user_id).mssv = None
        assert client.get("/api/registrations/me").status_code == 403


def test_TC_27_TC_31_outcome_keys_across_cycles(engine, setup_event):
    service, event, [student], _ = setup_event()
    service.clock.set(before_start(120))
    service.request_participation(student, event)
    service.cancel_participation(student, event, 1)
    service.cancel_participation(student, event, 1)
    service.clock.advance(timedelta(seconds=1))
    service.request_participation(student, event)
    service.request_participation(student, event)
    with Session(engine) as db:
        pair = db.scalars(
            select(Participation).filter_by(event_id=event, user_id=student.user_id)
        ).one()
        prefix = f"participation:{pair.id}:"
    assert sorted(snapshot(engine, event)[2]) == sorted(
        [
            (student.user_id, "N1", prefix + "1:1:N1"),
            (student.user_id, "N2", prefix + "1:2:N2"),
            (student.user_id, "N1", prefix + "2:3:N1"),
        ]
    )


def test_TC_25_TC_62_release_outcome_keys_after_retry(engine, setup_event):
    service, event, _, first = queued(setup_event)
    second = another_guest(engine)
    service.clock.advance(timedelta(seconds=1))
    service.request_participation(second, event)
    service.clock.set(before_start(72))
    assert len(service.process_due(event)) == 2
    assert not service.process_due(event)
    with Session(engine) as db:
        ids = dict(
            db.execute(
                select(Participation.user_id, Participation.id).filter_by(event_id=event)
            ).all()
        )
    assert sorted(snapshot(engine, event)[2]) == sorted(
        [
            (user, kind, f"participation:{ids[user]}:1:2:{kind}")
            for user, kind in [(first.user_id, "N1"), (second.user_id, "PendingFullFailure")]
        ]
    )


def test_notice_text_survives_postgres_replay(engine, setup_event):
    service, event, [student], _ = setup_event()
    for _ in range(2):
        service.request_participation(student, event)
    for _ in range(2):
        service.cancel_participation(student, event, 1)
    with Session(engine) as db:
        notices = db.scalars(
            select(NotificationMessage).filter_by(event_id=event).order_by(NotificationMessage.id)
        ).all()
        assert [(n.kind, n.subject, n.body) for n in notices] == [
            (
                "N1",
                "Registration confirmed: T",
                "You are registered for 'T' starting at 2026-06-01 16:00 (UTC+07:00).",
            ),
            ("N2", "Registration cancelled: T", "Your registration for 'T' was cancelled."),
        ]
