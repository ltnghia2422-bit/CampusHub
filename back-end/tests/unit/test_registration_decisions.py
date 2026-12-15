"""F04/F05 service decisions with repository and notification ports isolated."""

from datetime import datetime, timedelta
from types import SimpleNamespace as Row
from unittest.mock import Mock, call

import pytest

from app.core.clock import FixedClock
from app.core.errors import ForbiddenError, NotFoundError
from app.models.identity import AccountStatus
from app.models.participation import NoticeKind
from app.models.participation import ParticipationStatus as S
from app.notifications.service import NoticeData
from app.registrations.repository import RegistrationRepository
from app.registrations.service import (
    Account,
    Identity,
    Notifications,
    PriorityReleaseTask,
    RegistrationError,
    RegistrationService,
    _notice,
)

NOW = datetime.fromisoformat("2030-01-14T09:00:00+07:00")
USER = Row(user_id=7)
ACTIVE = AccountStatus.ACTIVE
STUDENT = Account(ACTIVE, "20000001")
GUEST = Account(ACTIVE, None)
OWNER = Account(ACTIVE, "20000001", organizer_enabled=True)
DISABLED = Account(AccountStatus.DISABLED, "20000001", organizer_enabled=True)


def pair(status, user=7):
    return Row(
        id=user + 10,
        user_id=user,
        event_id=12,
        cycle_no=2,
        status=status,
        requested_at=NOW - timedelta(days=1),
        changed_at=NOW,
    )


def transition(tx, row, status, at):
    row.status = status
    row.changed_at = at
    return 3


@pytest.fixture
def svc():
    repo = Mock(spec=RegistrationRepository)
    repo.lock_event.return_value = Row(
        id=12,
        title="Fair",
        status="Published",
        owner_id=7,
        starts_at=NOW + timedelta(hours=72),
        cutoff_at=NOW + timedelta(days=1),
        capacity=2,
    )
    repo.current.return_value = None
    repo.registered.return_value = 1
    repo.transition.side_effect = transition
    identity = Mock(spec=Identity)
    identity.current_account.return_value = STUDENT
    return RegistrationService(
        Mock(), repo, identity, Mock(spec=Notifications), None, FixedClock(NOW)
    )


@pytest.mark.parametrize("previous", [None, S.CANCELLED_BY_USER, S.REJECTED_FULL])
def test_TC_24_A_student_allocates_once(svc, previous):
    old = pair(previous) if previous else None
    svc.repo.current.return_value = old
    svc.repo.accept.return_value = pair(S.REGISTERED), 1
    result = svc.request_participation(USER, 12)
    tx = svc.store.begin.return_value
    svc.repo.accept.assert_called_once_with(tx, 12, 7, old, S.REGISTERED, NOW)
    assert (result.status, result.remaining_seats) == (S.REGISTERED, 0)
    svc.notifications.record_outcome.assert_called_once_with(
        tx,
        outcome_key="participation:17:2:1:N1",
        recipients={7},
        notice=NoticeData(
            NoticeKind.N1,
            "Registration confirmed: Fair",
            "You are registered for 'Fair' starting at 2030-01-17 09:00 (UTC+07:00).",
            12,
        ),
    )


@pytest.mark.parametrize("status", [S.REGISTERED, S.PENDING_CONFIRMATION])
def test_TC_27_replay_even_after_cutoff(svc, status):
    svc.repo.current.return_value = pair(status)
    svc.clock.advance(timedelta(days=1))
    assert svc.request_participation(USER, 12).status == status
    svc.repo.accept.assert_not_called()
    svc.notifications.record_outcome.assert_not_called()


@pytest.mark.parametrize("full,error", [(True, "Event Full"), (False, "Event unavailable")])
def test_refusal_before_accept(svc, full, error):
    if full:
        svc.repo.registered.return_value = 2
    else:
        svc.repo.current.return_value = pair(S.CANCELLED_BY_ORGANIZER)
    with pytest.raises(RegistrationError, match=error):
        svc.request_participation(USER, 12)
    svc.repo.accept.assert_not_called()
    svc.notifications.record_outcome.assert_not_called()


def test_TC_24_B_pending_keeps_seat_free(svc):
    svc.clock.advance(-timedelta(seconds=1))
    svc.identity.current_account.return_value = GUEST
    svc.repo.accept.return_value = pair(S.PENDING_CONFIRMATION), 1
    result = svc.request_participation(USER, 12)
    assert (result.status, result.remaining_seats) == (S.PENDING_CONFIRMATION, 1)
    svc.repo.pending.assert_not_called()
    svc.notifications.record_outcome.assert_not_called()


@pytest.mark.parametrize("missing", [True, False])
def test_release_reloads_committed_pair(svc, missing):
    svc.identity.current_account.return_value = GUEST
    pending = pair(S.PENDING_CONFIRMATION)
    svc.repo.accept.return_value = pending, 1
    svc.repo.current.side_effect = [None, None if missing else pending]
    svc.repo.pending.return_value = [pending]
    svc.repo.registered.side_effect = [1, 1, 2]
    if missing:
        with pytest.raises(RuntimeError, match="Missing participation"):
            svc.request_participation(USER, 12)
        svc.store.rollback.assert_called_once()
        svc.store.commit.assert_called_once()
    else:
        result = svc.request_participation(USER, 12)
        assert (result.status, result.remaining_seats) == (S.REGISTERED, 0)
        assert svc.store.commit.call_count == 2


def test_release_fifo_and_capacity(svc):
    svc.repo.due_events.return_value = [12]
    svc.repo.pending.return_value = [pair(S.PENDING_CONFIRMATION, i) for i in (8, 7)]
    assert PriorityReleaseTask(svc).tick() == 2
    tx = svc.store.begin.return_value
    svc.repo.due_events.assert_called_once_with(tx, NOW + timedelta(hours=72))
    assert svc.notifications.record_outcome.call_args_list == [
        call(
            tx,
            outcome_key="participation:18:2:3:N1",
            recipients={8},
            notice=NoticeData(
                NoticeKind.N1,
                "Registration confirmed: Fair",
                "You are registered for 'Fair' starting at 2030-01-17 09:00 (UTC+07:00).",
                12,
            ),
        ),
        call(
            tx,
            outcome_key="participation:17:2:3:PendingFullFailure",
            recipients={7},
            notice=NoticeData(
                NoticeKind.PENDING_FULL_FAILURE,
                "Registration unsuccessful",
                "Registration unsuccessful — Event full",
                12,
            ),
        ),
    ]


@pytest.mark.parametrize("missing", [True, False])
def test_release_skips_missing_or_early_event(svc, missing):
    if missing:
        svc.repo.lock_event.return_value = None
    else:
        svc.clock.advance(-timedelta(seconds=1))
    assert svc.process_due(12) == []
    svc.repo.pending.assert_not_called()


@pytest.mark.parametrize(
    ("account", "status", "error"),
    [
        (DISABLED, S.REGISTERED, "Inactive account"),
        (STUDENT, None, "Participation unavailable"),
        (STUDENT, S.REJECTED_FULL, "Participation unavailable"),
        (STUDENT, S.REGISTERED, "Registration Closed"),
        (STUDENT, S.PENDING_CONFIRMATION, "Stale cycle"),
    ],
)
def test_cancel_refused_without_side_effects(svc, account, status, error):
    svc.identity.current_account.return_value = account
    svc.repo.current.return_value = pair(status) if status else None
    svc.clock.advance(timedelta(days=1))
    with pytest.raises(RegistrationError, match=error):
        svc.cancel_participation(USER, 12, 1 if error == "Stale cycle" else 2)
    svc.repo.transition.assert_not_called()
    svc.notifications.record_outcome.assert_not_called()


@pytest.mark.parametrize("status", [S.REGISTERED, S.PENDING_CONFIRMATION])
def test_TC_29_cancel_then_replay(svc, status):
    svc.repo.current.return_value = pair(status)
    if status == S.PENDING_CONFIRMATION:
        svc.clock.advance(timedelta(days=1))
    result = svc.cancel_participation(USER, 12, 2)
    assert (result.status, result.remaining_seats) == (S.CANCELLED_BY_USER, 1)
    assert svc.cancel_participation(USER, 12, 2) == result
    svc.repo.transition.assert_called_once()
    svc.notifications.record_outcome.assert_called_once_with(
        svc.store.begin.return_value,
        outcome_key="participation:17:2:3:N2",
        recipients={7},
        notice=NoticeData(
            NoticeKind.N2,
            "Registration cancelled: Fair",
            "Your registration for 'Fair' was cancelled.",
            12,
        ),
    )


def test_event_cancel_requires_timestamp_and_uses_callers_transaction(svc):
    tx = object()
    event = svc.repo.lock_event.return_value
    event.status = "Cancelled"
    event.cancelled_at = None
    with pytest.raises(RegistrationError, match="Expected a cancelled event"):
        svc.cancel_for_event(tx, 12)
    svc.repo.transition.assert_not_called()
    event.cancelled_at = NOW
    rows = [pair(S.REGISTERED), pair(S.PENDING_CONFIRMATION, 8)]
    svc.repo.active_pairs.return_value = rows
    assert svc.cancel_for_event(tx, 12) == [7, 8]
    assert svc.repo.transition.call_args_list == [
        call(tx, row, S.CANCELLED_BY_ORGANIZER, NOW) for row in rows
    ]
    svc.store.commit.assert_not_called()
    svc.notifications.record_outcome.assert_not_called()


@pytest.mark.parametrize(
    "account,owner,error",
    [
        (STUDENT, 7, ForbiddenError),
        (DISABLED, 7, ForbiddenError),
        (OWNER, None, NotFoundError),
        (OWNER, 8, ForbiddenError),
    ],
)
def test_roster_access_before_reading_personal_data(svc, account, owner, error):
    svc.identity.current_account.return_value = account
    svc.repo.roster_event.return_value = Row(owner_id=owner) if owner else None
    with pytest.raises(error):
        svc.registrants(USER, 12)
    svc.repo.roster_page.assert_not_called()
    svc.repo.roster_counts.assert_not_called()


def test_roster_filter_does_not_change_totals(svc):
    svc.identity.current_account.return_value = OWNER
    svc.repo.roster_event.return_value = Row(owner_id=7, capacity=30)
    svc.repo.roster_counts.return_value = {S.REGISTERED: 12, S.PENDING_CONFIRMATION: 3}
    user = Row(full_name="Mai", mssv="20000002", email="mai@example.test")
    svc.repo.roster_page.return_value = 11, [(pair(S.REGISTERED, 8), user)]
    view = svc.registrants(USER, 12, q=" Mai ", status=S.REGISTERED, page=2)
    svc.repo.roster_page.assert_called_once_with(
        svc.store.begin.return_value, 12, "Mai", S.REGISTERED, 10, 10
    )
    assert (view.total, view.items[0].full_name) == (11, "Mai")
    assert (view.summary.registered, view.summary.pending, view.summary.rejected_full) == (12, 3, 0)


@pytest.mark.parametrize("account", [GUEST, DISABLED])
def test_history_requires_active_student(svc, account):
    svc.identity.current_account.return_value = account
    with pytest.raises(ForbiddenError):
        svc.my_registrations(USER)
    svc.repo.history_page.assert_not_called()


@pytest.mark.parametrize("cancelled", [False, True])
def test_history_scoped_to_student(svc, cancelled):
    event = Row(
        id=12,
        title="Fair",
        location="Hall",
        starts_at=NOW,
        ends_at=NOW + timedelta(hours=1),
        status="Cancelled" if cancelled else "Published",
        cancellation_reason="Rain" if cancelled else None,
        cancelled_at=NOW if cancelled else None,
    )
    status = S.CANCELLED_BY_ORGANIZER if cancelled else S.REGISTERED
    change = Row(
        cycle_no=2,
        change_no=2 if cancelled else 1,
        from_status=S.REGISTERED if cancelled else None,
        to_status=status,
        occurred_at=NOW,
    )
    svc.repo.history_page.return_value = 1, [(pair(status), event, [change])]
    view = svc.my_registrations(USER)
    svc.repo.history_page.assert_called_once_with(svc.store.begin.return_value, 7, 0, 10)
    (item,) = view.items
    assert (item.status, item.cancelled_at, item.cancellation_reason) == (
        status,
        event.cancelled_at,
        event.cancellation_reason,
    )
    assert item.history[0].from_status == change.from_status


def test_notice_midnight_conversion_and_title(svc):
    event = svc.repo.lock_event.return_value
    event.title = "Music & Art <Workshop>"
    event.starts_at = datetime.fromisoformat("2030-01-17T17:05:00+00:00")
    svc.repo.accept.return_value = pair(S.REGISTERED), 1
    svc.request_participation(USER, 12)
    notice = svc.notifications.record_outcome.call_args.kwargs["notice"]
    assert notice.subject == "Registration confirmed: Music & Art <Workshop>"
    assert notice.body == (
        "You are registered for 'Music & Art <Workshop>' starting at 2030-01-18 00:05 (UTC+07:00)."
    )


def test_notice_rejects_kinds_owned_by_other_modules(svc):
    with pytest.raises(ValueError, match="Unsupported registration notice: N4"):
        _notice(svc.repo.lock_event.return_value, NoticeKind.N4)
