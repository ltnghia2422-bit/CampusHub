"""UC-10 validation, boundaries and transaction ordering."""

from datetime import datetime, timedelta
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from app.core.clock import FixedClock
from app.models.identity import AccountStatus
from app.models.participation import Participation, ParticipationStatus
from app.registrations.schemas import RegistrationRequest
from app.registrations.service import Account, RegistrationError, RegistrationService

C = datetime.fromisoformat("2030-01-17T09:00:00+07:00")
P = SimpleNamespace(user_id=1)


@pytest.fixture
def service():
    target = RegistrationService(Mock(), Mock(), Mock(), Mock(), Mock(), FixedClock(C))
    target.repo.lock_event.return_value = SimpleNamespace(
        status="Published", cutoff_at=C, starts_at=C + timedelta(hours=72), capacity=2
    )
    target.identity.current_account.return_value = Account(AccountStatus.ACTIVE, None)
    target.repo.current.return_value = None
    target.repo.registered.return_value = 1
    return target


@pytest.mark.parametrize("value", [0, -2, True, 3.4])
def test_request_validation(value):
    with pytest.raises(ValidationError):
        RegistrationRequest(eventId=value)
    with pytest.raises(ValidationError):
        RegistrationRequest(eventId=12, userId=1)
    assert RegistrationRequest(eventId=12).event_id == 12


@pytest.mark.parametrize("seconds", [0, 1])
def test_TC_58_closed(service, seconds):
    service.clock.advance(timedelta(seconds=seconds))
    with pytest.raises(RegistrationError, match="Registration Closed"):
        service.request_participation(P, 12)
    service.repo.accept.assert_not_called()
    service.notifications.record_outcome.assert_not_called()


@pytest.mark.parametrize("status", ["Draft", "Cancelled", "Rejected", "PendingApproval"])
def test_TC_106_unavailable(service, status):
    service.repo.lock_event.return_value.status = status
    with pytest.raises(
        RegistrationError, match="Event Cancelled" if status == "Cancelled" else "Event unavailable"
    ):
        service.request_participation(P, 12)
    service.repo.accept.assert_not_called()


def test_inactive(service):
    service.identity.current_account.return_value = Account(AccountStatus.DISABLED, "20000001")
    with pytest.raises(RegistrationError, match="Inactive account"):
        service.request_participation(P, 12)
    service.repo.accept.assert_not_called()


@pytest.mark.parametrize("interrupted", [True, False])
def test_TC_64_release_after_commit(service, interrupted):
    first, second = object(), object()
    service.store.begin.side_effect = [first, second]
    service.repo.lock_event.return_value.cutoff_at = C + timedelta(hours=24)
    pending = Participation(
        event_id=12,
        status=ParticipationStatus.PENDING_CONFIRMATION,
        cycle_no=1,
        requested_at=C,
        changed_at=C,
    )
    accepted = Participation(
        event_id=12, status=ParticipationStatus.REGISTERED, cycle_no=1, requested_at=C, changed_at=C
    )
    service.repo.accept.return_value = (pending, 1)
    service.repo.current.side_effect = [None, accepted]
    service.repo.registered.side_effect = [1, 2]

    def release(tx, event_id):
        assert tx is second and event_id == 12
        service.store.commit.assert_called_once_with(first)
        if interrupted:
            raise RuntimeError("interrupted")

    service.release.process_due.side_effect = release
    if interrupted:
        with pytest.raises(RuntimeError, match="interrupted"):
            service.request_participation(P, 12)
        service.store.rollback.assert_called_once_with(second)
    else:
        response = service.request_participation(P, 12)
        assert response.model_dump(mode="json", by_alias=True) == {
            "eventId": 12,
            "status": "Registered",
            "cycleNo": 1,
            "requestedAt": C.isoformat(),
            "changedAt": C.isoformat(),
            "remainingSeats": 0,
        }
        assert service.store.commit.call_count == 2
    service.notifications.record_outcome.assert_not_called()
