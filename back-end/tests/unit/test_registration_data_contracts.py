"""F04/F05 data and HTTP boundaries. SQL shape checks complement PostgreSQL integration tests."""

from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException
from sqlalchemy.dialects import postgresql

from app.core.errors import AppError
from app.models.participation import Participation
from app.models.participation import ParticipationStatus as State
from app.registrations import router
from app.registrations.repository import RegistrationRepository

repo = RegistrationRepository()
now = datetime(2026, 12, 20, tzinfo=UTC)


def sql(stmt):
    return str(stmt.compile(dialect=postgresql.dialect()))


def test_seat_lock_and_roster_lock_differ():
    tx = Mock()
    repo.lock_event(tx, 42)
    write = tx.session.scalar.call_args.args[0]
    assert sql(write).endswith("FOR UPDATE")
    assert write.get_execution_options()["populate_existing"]
    repo.roster_event(tx, 42)
    assert sql(tx.session.scalar.call_args.args[0]).endswith("FOR SHARE")


def test_reregistration_resets_attendance_and_preserves_change_order():
    tx = Mock()
    pair = Participation(
        id=8, cycle_no=2, status=State.CANCELLED_BY_USER, attended_at=now, attended_by=9
    )
    tx.session.execute.return_value.scalar_one.return_value = 4
    updated, n = repo.accept(tx, 5, 6, pair, State.REGISTERED, now)
    change = tx.session.add.call_args.args[0]
    assert updated is pair and pair.cycle_no == 3
    assert n == change.change_no == 5 and change.cycle_no == 3
    assert change.from_status == State.CANCELLED_BY_USER and change.to_status == State.REGISTERED
    assert pair.attended_at is None and pair.attended_by is None
    assert pair.requested_at == pair.changed_at == now


def test_initial_pending_has_no_previous_state():
    tx = Mock()
    pair, n = repo.accept(tx, 5, 6, None, State.PENDING_CONFIRMATION, now)
    assert (pair.user_id, pair.event_id, pair.cycle_no, n) == (6, 5, 1, 1)
    change = tx.session.add.call_args.args[0]
    assert change.from_status is None and change.to_status == State.PENDING_CONFIRMATION
    tx.session.execute.assert_not_called()


@pytest.mark.parametrize(
    "attended,clause", [(True, "IS NOT NULL"), (False, "IS NULL"), (None, None)]
)
def test_roster_filter_applies_to_count_and_page(attended, clause):
    tx = Mock()
    count = Mock()
    count.scalar_one.return_value = 1
    pair, user = object(), object()
    tx.session.execute.side_effect = [count, [(pair, user)]]
    state = State.REGISTERED if attended is not None else None
    q = "A%B" if attended is not None else ""
    assert repo.roster_page(tx, 9, q, state, 0, 10, attended=attended) == (1, [(pair, user)])
    for call in tx.session.execute.call_args_list:
        stmt = sql(call.args[0])
        assert "participations.event_id =" in stmt
        if clause:
            assert "participations.attended_at " + clause in stmt
            assert "users.full_name =" in stmt and "users.mssv =" in stmt
            assert "A%B" not in stmt and " LIKE " not in stmt
        else:
            assert "attended_at IS" not in stmt
    assert "requested_at DESC, participations.id DESC" in stmt


@pytest.mark.parametrize("page", ["history", "roster"])
def test_empty_page_avoids_second_query(page):
    tx = Mock()
    tx.session.execute.return_value.scalar_one.return_value = 10
    result = (
        repo.history_page(tx, 8, 10, 10)
        if page == "history"
        else repo.roster_page(tx, 8, "", None, 10, 10)
    )
    assert result == (10, [])
    tx.session.execute.assert_called_once()


def test_history_groups_changes_by_pair_including_empty_history():
    tx = Mock()
    first, second = SimpleNamespace(id=1), SimpleNamespace(id=2)
    count = Mock()
    count.scalar_one.return_value = 2
    tx.session.execute.side_effect = [count, [(first, 7, 1), (first, 7, 2), (second, 8, None)]]
    assert repo.history_page(tx, 9, 0, 10) == (2, [(first, 7, [1, 2]), (second, 8, [])])
    assert "participations.user_id =" in sql(tx.session.execute.call_args.args[0])


@pytest.mark.parametrize("event_id", [None, 8])
def test_F08_totals_count_capacity_once_and_exclude_inactive_attendance(event_id):
    tx = Mock()
    tx.session.execute.return_value = [
        (8, "Published", 5, "Registered", 3, 2),
        (8, "Published", 5, "CancelledByUser", 1, 1),
    ]
    if event_id is None:
        tx.session.execute.return_value.append((9, "Draft", 7, None, None, None))
    events, capacity, states, present = repo.organizer_totals(tx, 3, event_id)
    assert capacity == (12 if event_id is None else 5)
    assert events["Published"] == 1 and events["Draft"] == int(event_id is None)
    assert states == {"Registered": 3, "CancelledByUser": 1} and present == 2
    stmt = sql(tx.session.execute.call_args.args[0])
    assert "events.owner_id =" in stmt and ("events.id = %" in stmt) == (event_id is not None)


@pytest.mark.parametrize(
    "reason,status",
    [
        ("Inactive account", 403),
        ("Participation unavailable", 404),
        ("Event unavailable", 404),
        ("Event Full", 409),
    ],
)
@pytest.mark.parametrize("cancel", [True, False])
def test_write_error_contract(reason, status, cancel):
    service, actor = Mock(), object()
    error = router.RegistrationError(reason)
    with pytest.raises(AppError) as raised:
        if cancel:
            service.cancel_participation.side_effect = error
            router.cancel_participation(7, SimpleNamespace(expected_cycle=2), actor, service)
        else:
            service.request_participation.side_effect = error
            router.request_participation(7, actor, service)
    assert raised.value.status_code == status and raised.value.__cause__ is error
    if status == 409:
        assert raised.value.code == "event_full"


@pytest.mark.parametrize(
    "configured,supplied,available,expected",
    [
        (False, None, True, 503),
        (True, None, True, 403),
        (True, "wrong", True, 403),
        (True, "valid", False, 503),
        (True, "valid", True, 200),
    ],
)
def test_scheduler_denies_before_tick(monkeypatch, configured, supplied, available, expected):
    monkeypatch.setenv("SCHEDULER_SECRET", "valid" if configured else " ")
    task = Mock()
    task.tick.return_value = 2
    request = Mock()
    request.app.state.release_task = task if available else None
    if expected == 200:
        assert router.trigger_release(request, supplied) == {"processed": 2}
        task.tick.assert_called_once_with()
    else:
        with pytest.raises(HTTPException) as exc:
            router.trigger_release(request, supplied)
        assert exc.value.status_code == expected
        task.tick.assert_not_called()


def test_notifications_required_before_any_write():
    from app.registrations.service import NotificationsUnavailable

    store = Mock()
    service = router.registration_service(store, Mock(), Mock(), None)
    with pytest.raises(NotificationsUnavailable):
        service.request_participation(Mock(), 8)
    store.begin.assert_not_called()
    assert router.build_release_task({router.get_registration_notifications: lambda: None}) is None


def test_read_routes_keep_actor_and_pagination():
    svc, actor = Mock(), object()
    assert (
        router.registrants(8, actor, svc, "A", State.REGISTERED, 3) is svc.registrants.return_value
    )
    svc.registrants.assert_called_once_with(actor, 8, q="A", status=State.REGISTERED, page=3)
    assert router.my_registrations(actor, svc, 4) is svc.my_registrations.return_value
    svc.my_registrations.assert_called_once_with(actor, page=4)


def test_pending_fifo_tie_break_and_active_scope():
    tx = Mock()
    tx.session.scalars.return_value = [7, 9]
    assert repo.pending(tx, 8) == [7, 9]
    stmt = tx.session.scalars.call_args.args[0]
    assert "ORDER BY participations.requested_at, participations.id" in sql(stmt)
    assert State.PENDING_CONFIRMATION in stmt.compile().params.values()
    assert repo.active_pairs(tx, 8) == [7, 9]
    params = tx.session.scalars.call_args.args[0].compile().params
    assert [State.REGISTERED, State.PENDING_CONFIRMATION] in params.values()
