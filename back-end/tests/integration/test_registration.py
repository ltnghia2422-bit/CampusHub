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

from app.core.clock import FixedClock
from app.core.database import build_session_factory
from app.core.store import SQLAlchemyStore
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
from app.registrations.service import Account, RegistrationError, RegistrationService

NOW = before_start(72) - timedelta(seconds=1)


@dataclass(frozen=True)
class Caller:
    user_id: int


class Identity:
    def current_account(self, tx, principal):
        user = tx.session.get_one(User, principal.user_id)
        return Account(AccountStatus(user.status), user.mssv)


class Notices:
    def record_outcome(self, tx, *, outcome_key, recipient_id, event_id, kind):
        msg = NotificationMessage(
            outcome_key=outcome_key,
            kind=kind,
            event_id=event_id,
            subject="Registered",
            body="Registered",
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
    from app.core.store import transaction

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


def test_TC_107_cancel_http(engine, setup_event):
    from fastapi.testclient import TestClient

    from app.main import create_app
    from app.registrations.router import current_principal, registration_service

    service, event, [student], guest = setup_event()
    service.request_participation(student, event)
    app = create_app()
    url = f"/api/registrations/events/{event}/cancel"
    body = {"expectedCycle": 1}
    with TestClient(app) as client:
        assert client.post(url, json=body).status_code == 503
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
