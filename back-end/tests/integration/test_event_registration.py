"""UC-09 integration on PostgreSQL with the actual Events and Registrations services."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from datetime import timedelta
from threading import Barrier
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session
from support import before_start
from test_registration import another_guest, queued, seed_pair, snapshot
from test_registration import setup_event as setup_event

from app.core.store import transaction
from app.events.repository import EventCancellationRepository
from app.events.service import (
    CancellationDependencies,
    EventForbiddenError,
    EventService,
    EventValidationError,
    ParticipationRecord,
)
from app.models import Event, Notification, NotificationMessage, Participation
from app.models.events import EventReview
from app.registrations.repository import RegistrationRepository
from app.registrations.service import RegistrationError


class Identity:
    def require_organizer(self, principal):
        if not principal.can_organize():
            raise EventForbiddenError()

    def require_owner(self, tx, principal, owner_id):
        if principal.user_id != owner_id:
            raise EventForbiddenError()


class Notices:
    """Test-only N4 writer. Fail after flushing the message and all recipients."""

    def __init__(self, fail=False):
        self.calls = 0
        self.fail = fail

    def record_outcome(self, tx, outcome_key, recipients, notice):
        kind, event_id = notice.kind.value, notice.event_id
        self.calls += 1
        assert kind == "N4" and outcome_key == f"event_cancel:{event_id}"
        assert tx.session.get_one(Event, event_id).status == "Cancelled"
        assert (
            tx.session.scalar(
                select(func.count())
                .select_from(Participation)
                .where(
                    Participation.event_id == event_id,
                    Participation.status.in_(["Registered", "PendingConfirmation"]),
                )
            )
            == 0
        )
        notice = NotificationMessage(
            outcome_key=outcome_key,
            event_id=event_id,
            kind=kind,
            subject=notice.subject,
            body=notice.body,
        )
        tx.session.add(notice)
        tx.session.flush()
        tx.session.add_all([Notification(message_id=notice.id, recipient_id=i) for i in recipients])
        tx.session.flush()
        if self.fail:
            raise RuntimeError("N4 after flush")


def assemble(service, notices, repo=None):
    return EventService(
        Mock(),
        Identity(),
        notices,
        service.clock,
        cancellation=CancellationDependencies(
            service.store, repo or EventCancellationRepository(), service, Identity()
        ),
    )


def owner_of(engine, event):
    with Session(engine) as db:
        return SimpleNamespace(
            user_id=db.get_one(Event, event).owner_id, student_id=None, can_organize=lambda: True
        )


def add_review(engine, event):
    with Session(engine) as db, db.begin():
        row = db.get_one(Event, event)
        review = EventReview(
            event_id=event,
            kind="PublishedRevision",
            base_event_version=row.version,
            proposed_title="Edited",
            proposed_description=row.description,
            proposed_location=row.location,
            proposed_capacity=row.capacity,
            proposed_starts_at=row.starts_at,
            proposed_ends_at=row.ends_at,
            proposed_cutoff_at=row.cutoff_at,
        )
        db.add(review)
        db.flush()
        return review.id


@pytest.mark.parametrize("offset", [-1, 0, 1])
def test_TC_19_TC_68_TC_69_TC_70_TC_106(engine, setup_event, offset):
    service, event, [student], guest = queued(setup_event)
    owner = owner_of(engine, event)
    other = another_guest(engine)
    with Session(engine) as db, db.begin():
        seed_pair(db, student.user_id, event, ["Registered", "CancelledByUser"])
        seed_pair(db, other.user_id, event, ["PendingConfirmation", "RejectedFull"])
    review = add_review(engine, event)
    notices = Notices()
    events = assemble(service, notices)
    service.clock.set(before_start(24) + timedelta(seconds=offset))
    baseline = snapshot(engine, event)
    with pytest.raises(EventForbiddenError):
        events.cancel_event(
            SimpleNamespace(user_id=guest.user_id, can_organize=lambda: True), event, "Rain"
        )
    with pytest.raises(EventValidationError):
        events.cancel_event(owner, event, "  ")
    if offset > 0:
        with pytest.raises(EventValidationError):
            events.cancel_event(owner, event, "Rain")
        assert snapshot(engine, event) == baseline and notices.calls == 0
        with Session(engine) as db:
            assert db.get_one(EventReview, review).invalidated_at is None
            assert db.get_one(Event, event).version == 1
        return
    result = events.cancel_event(owner, event, "  Rain  ")
    assert result.version == 2 and result.status == "Cancelled" and result.registered_count == 0
    assert result.cancellation_reason == "Rain" and result.cancelled_at == service.clock.now()
    saved = snapshot(engine, event)
    pairs, changes, inbox = saved
    assert pairs[2:] == baseline[0][2:]
    assert [p[1] for p in pairs[:2]] == ["CancelledByOrganizer"] * 2
    assert changes == baseline[1] + [
        (p[0], 2, p[1], "CancelledByOrganizer") for p in baseline[0][:2]
    ]
    assert sorted(inbox) == sorted((p[0], "N4", f"event_cancel:{event}") for p in pairs[:2])
    with Session(engine) as db:
        row = db.get_one(EventReview, review)
        assert row.invalidated_at == result.cancelled_at and row.status == "PendingReview"
        assert row.reviewer_id is None and row.decision_note is None
    assert events.cancel_event(owner, event, "Retry") == result
    assert service.process_due(event) == []
    with pytest.raises(RegistrationError, match="Event Cancelled"):
        service.request_participation(student, event)
    assert snapshot(engine, event) == saved and notices.calls == 1


def test_N4_failure_rolls_back_event_revision_and_pairs(engine, setup_event):
    service, event, _, _ = queued(setup_event)
    owner = owner_of(engine, event)
    review = add_review(engine, event)
    baseline = snapshot(engine, event)
    notices = Notices(fail=True)
    with pytest.raises(RuntimeError, match="N4 after flush"):
        assemble(service, notices).cancel_event(owner, event, "Rain")
    assert notices.calls == 1 and snapshot(engine, event) == baseline
    with Session(engine) as db:
        row = db.get_one(Event, event)
        assert row.version == 1 and row.status == "Published"
        assert row.cancelled_at is None and row.cancellation_reason is None
        assert db.get_one(EventReview, review).invalidated_at is None
        assert (
            db.scalar(select(NotificationMessage.id).where(NotificationMessage.event_id == event))
            is None
        )
    assert assemble(service, Notices()).cancel_event(owner, event, "Retry").version == 2


def test_TC_68_clock_after_lock(engine, setup_event):
    service, event, _, _ = queued(setup_event)
    service.clock.set(before_start(24))

    class Delayed(EventCancellationRepository):
        def lock_event(self, tx, event_id):
            row = super().lock_event(tx, event_id)
            service.clock.advance(timedelta(seconds=1))
            return row

    with pytest.raises(EventValidationError):
        assemble(service, Notices(), Delayed()).cancel_event(owner_of(engine, event), event, "Rain")


@pytest.mark.parametrize(
    "other,first_lock",
    [("cancel", None), ("release", None), ("release", "release"), ("release", "cancel")],
)
def test_TC_89_TC_106_race_on_real_event_lock(engine, setup_event, other, first_lock):
    service, event, _, guest = queued(setup_event)
    service.clock.set(before_start(72))
    owner = owner_of(engine, event)
    barrier = Barrier(2, timeout=20)
    pids = set()

    def ordered_lock(tx, event_id, operation, lock):
        # cancel_for_event reuses the event transaction and must not rejoin the barrier.
        if tx.session.info.get("joined"):
            return lock(tx, event_id)
        tx.session.info["joined"] = True
        tx.session.execute(text("SET LOCAL statement_timeout='15s'"))
        pids.add(tx.session.scalar(select(func.pg_backend_pid())))
        if first_lock == operation:
            row = lock(tx, event_id)
            barrier.wait()
            return row
        barrier.wait()
        return lock(tx, event_id)

    class RaceEvents(EventCancellationRepository):
        def lock_event(self, tx, event_id):
            return ordered_lock(tx, event_id, "cancel", super().lock_event)

    class RaceRegistration(RegistrationRepository):
        def lock_event(self, tx, event_id):
            return ordered_lock(tx, event_id, "release", super().lock_event)

    service = replace(service, repo=RaceRegistration())
    notices = Notices()
    events = assemble(service, notices, RaceEvents())
    with ThreadPoolExecutor(2) as pool:
        first = pool.submit(events.cancel_event, owner, event, "Rain")
        second = (
            pool.submit(service.process_due, event)
            if other == "release"
            else pool.submit(events.cancel_event, owner, event, "Rain")
        )
        assert first.result().version == 2
        result = second.result()
    released = other == "release" and bool(result)
    if first_lock is not None:
        assert released == (first_lock == "release")
    assert len(pids) == 2 and notices.calls == 1
    pairs, history, inbox = snapshot(engine, event)
    assert [p[1] for p in pairs] == ["CancelledByOrganizer"] * 2
    assert len(history) == 4 + int(released)
    assert sorted(i[0] for i in inbox if i[1] == "N4") == sorted(p[0] for p in pairs)
    assert [i[0] for i in inbox if i[1] == "N1"] == ([guest.user_id] if released else [])


@pytest.mark.parametrize(
    "state,hours,full,expected",
    [
        (None, 73, False, ["register"]),
        ("RejectedFull", 73, False, ["register"]),
        ("CancelledByUser", 73, False, ["register"]),
        (None, 72, False, []),
        (None, 73, True, []),
        ("PendingConfirmation", 71, True, ["withdraw_pending"]),
        ("Registered", 73, True, ["cancel"]),
        ("Registered", 72, False, []),
        ("CancelledByOrganizer", 73, False, []),
    ],
)
def test_scr04_allowed_actions(engine, setup_event, state, hours, full, expected):
    service, event, _, guest = setup_event()
    service.clock.set(before_start(hours))
    events = assemble(service, Notices())
    with transaction(service.store) as tx:
        record = EventCancellationRepository().lock_event(tx, event)
    events._repo.get_event_with_details.return_value = replace(
        record, registered_count=2 if full else 1
    )
    events._repo.get_user_participation.return_value = (
        ParticipationRecord(guest.user_id, state, 1) if state else None
    )
    principal = SimpleNamespace(user_id=guest.user_id, student_id=None)
    assert events.details(principal, event).allowed_actions == expected
    assert events.details(None, event).allowed_actions == []


def test_TC_69_no_active_recipients(engine, setup_event):
    service, event, _, _ = setup_event()
    owner = owner_of(engine, event)
    notices = Notices()
    with Session(engine) as db, db.begin():
        row = db.get_one(Event, event)
        empty = Event(
            owner_id=owner.user_id,
            title="No participants",
            description=row.description,
            location=row.location,
            starts_at=row.starts_at,
            ends_at=row.ends_at,
            cutoff_at=row.cutoff_at,
            capacity=2,
            status="Published",
        )
        db.add(empty)
        db.flush()
        empty_id = empty.id
    outcome = assemble(service, notices).cancel_event(owner, empty_id, "Rain")
    assert outcome.version == 2 and outcome.status == "Cancelled"
    assert not notices.calls and snapshot(engine, empty_id) == ([], [], [])
