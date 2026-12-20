"""F08 owner authorization, attendance transitions and statistics without a database."""

from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from app.core.errors import ConflictError, ForbiddenError, NotFoundError
from app.models.identity import AccountStatus
from app.registrations.attendance import AttendanceChange, attendance, mark
from app.registrations.service import Account
from app.registrations.statistics import counts, dashboard, event_stats

NOW = datetime(2026, 12, 19, 2, 30, tzinfo=UTC)


@pytest.fixture
def service():
    svc = Mock()
    svc.identity.current_account.return_value = Account(AccountStatus.ACTIVE, None, True)
    event = SimpleNamespace(owner_id=7, title="Workshop", status="Published")
    svc.repo.lock_event.return_value = event
    svc.repo.roster_event.return_value = event
    svc.repo.current.return_value = SimpleNamespace(
        status="Registered", cycle_no=2, attended_at=None, attended_by=None
    )
    svc.clock.now.return_value = NOW
    return svc


@pytest.fixture
def owner():
    return SimpleNamespace(user_id=7)


@pytest.mark.parametrize(
    "registered,present,rate",
    [(0, None, None), (0, 0, None), (3, 0, None), (3, 1, 33.33), (3, 2, 66.67), (3, 3, 100)],
)
def test_F08_statistics_denominator(registered, present, rate):
    data = {
        "Registered": registered,
        "PendingConfirmation": 2,
        "CancelledByUser": 1,
        "CancelledByOrganizer": 2,
        "RejectedFull": 1,
    }
    result = counts(5, data, present)
    assert result.remaining == 5 - registered
    assert (result.pending, result.cancelled, result.rejected_full) == (2, 3, 1)
    assert result.attendance_rate == rate
    assert result.attended_count == present


@pytest.mark.parametrize("read", [event_stats, attendance])
@pytest.mark.parametrize("reason", ["missing", "not_owner", "not_organizer", "disabled"])
def test_F08_read_access(service, owner, read, reason):
    if reason == "missing":
        service.repo.roster_event.return_value = None
    elif reason == "not_owner":
        owner.user_id = 9
    else:
        service.identity.current_account.return_value = Account(
            AccountStatus.ACTIVE if reason == "not_organizer" else AccountStatus.DISABLED,
            None,
            reason == "disabled",
        )
    with pytest.raises(NotFoundError if reason == "missing" else ForbiddenError):
        read(5, owner, service)
    service.store.rollback.assert_called_once()
    service.repo.organizer_totals.assert_not_called()
    service.repo.roster_page.assert_not_called()


def test_F08_event_and_dashboard_scope(service, owner):
    service.repo.organizer_totals.return_value = (
        {"Published": 1},
        3,
        {"Registered": 2, "PendingConfirmation": 1},
        1,
    )
    single = event_stats(5, owner, service)
    assert (single.event_id, single.title, single.attendance_rate) == (5, "Workshop", 50)
    tx = service.store.begin.return_value
    service.repo.organizer_totals.assert_called_once_with(tx, 7, 5)
    all_events = dashboard(owner, service)
    service.repo.organizer_totals.assert_called_with(tx, 7)
    assert all_events.total_registrations == 3 and all_events.events == {"Published": 1}


@pytest.mark.parametrize("registered,present,rate", [(0, 0, None), (4, 0, None), (4, 1, 25)])
def test_F08_page_filter_does_not_change_denominator(service, owner, registered, present, rate):
    service.repo.attendance_totals.return_value = (registered, present)
    service.repo.roster_page.return_value = (0, [])
    result = attendance(5, owner, service, page=2, attended=True, q="  student  ")
    assert result.items == [] and result.attendance_rate == rate
    service.repo.roster_page.assert_called_once_with(
        service.store.begin.return_value, 5, "student", None, 10, 10, attended=True
    )


def test_F08_retry_preserves_first_timestamp_and_undo(service, owner):
    pair = service.repo.current.return_value
    check = AttendanceChange(attended=True, expectedCycle=2)
    first = mark(5, 8, check, owner, service)
    assert first.attended_at.isoformat() == "2026-12-19T09:30:00+07:00"
    assert pair.attended_by == 7
    assert mark(5, 8, check, owner, service) == first
    service.clock.now.assert_called_once()
    for _ in range(2):
        result = mark(5, 8, AttendanceChange(attended=False), owner, service)
        assert result.attended_at is pair.attended_at is pair.attended_by is None


@pytest.mark.parametrize("reason", ["stale", "pending", "cancelled", "missing", "foreign"])
def test_F08_failed_mark_rolls_back(service, owner, reason):
    pair = service.repo.current.return_value
    if reason == "pending":
        pair.status = "PendingConfirmation"
    if reason == "cancelled":
        service.repo.lock_event.return_value.status = "Cancelled"
    if reason == "missing":
        service.repo.current.return_value = None
    if reason == "foreign":
        owner.user_id = 10
    error = {"missing": NotFoundError, "foreign": ForbiddenError}.get(reason, ConflictError)
    with pytest.raises(error):
        mark(
            5,
            8,
            AttendanceChange(attended=True, expectedCycle=1 if reason == "stale" else 2),
            owner,
            service,
        )
    assert pair.attended_at is pair.attended_by is None
    service.store.commit.assert_not_called()
    service.store.rollback.assert_called_once()


@pytest.mark.parametrize(
    "payload",
    [{"attended": "false"}, {"attended": True, "expectedCycle": 0}, {"attended": True, "owner": 7}],
)
def test_F08_rejects_malformed_attendance(payload):
    with pytest.raises(ValidationError):
        AttendanceChange.model_validate(payload)
