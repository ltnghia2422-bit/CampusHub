"""Cross-module checks for Events and Registrations on PostgreSQL."""

from sqlalchemy.orm import Session
from support import before_start
from test_registration import queued
from test_registration import setup_event as setup_event

from app.events.repository import SqlAlchemyEventRepository
from app.events.schemas import EventFilter


def check_view(engine, event, user, status, count, cycle=1):
    with Session(engine) as session:
        repo = SqlAlchemyEventRepository(session)
        row = repo.get_user_participation(event, user.user_id)
        assert (row.status, row.cycle_no) == (status, cycle)
        assert repo.get_event_with_details(event).registered_count == count


def test_pending_does_not_take_seat_until_cutoff(engine, setup_event):
    service, event, _, guest = queued(setup_event)
    check_view(engine, event, guest, "PendingConfirmation", 1)
    service.clock.set(before_start(72))
    service.process_due(event)
    check_view(engine, event, guest, "Registered", 2)


def test_cancel_releases_seat_and_retry_keeps_count(engine, setup_event):
    service, event, [student], _ = queued(setup_event)
    service.request_participation(student, event)
    check_view(engine, event, student, "Registered", 2)
    for _ in range(2):
        service.cancel_participation(student, event, 1)
        check_view(engine, event, student, "CancelledByUser", 1)
    service.request_participation(student, event)
    check_view(engine, event, student, "Registered", 2, cycle=2)


def test_discovery_after_last_seat_and_cancel(engine, setup_event):
    service, event, [student], _ = queued(setup_event)

    def visible(available):
        with Session(engine) as db:
            repo = SqlAlchemyEventRepository(db)
            owner = repo.get_event_with_details(event).owner_id
            rows, total = repo.discover_published(
                filter_params=EventFilter(organizer_id=owner, available=available),
                now=service.clock.now(),
                limit=10,
                offset=0,
            )
            assert total == len(rows)
            return [row.id for row in rows]

    assert visible(None) == [event]
    assert visible(True) == [event]
    service.request_participation(student, event)
    assert visible(True) == []
    assert visible(None) == [event]
    service.cancel_participation(student, event, 1)
    assert visible(True) == [event]
