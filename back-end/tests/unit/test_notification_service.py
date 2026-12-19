"""Unit tests for NotificationService.record_outcome (#99, CH-401)."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.models.participation import NoticeKind
from app.notifications.service import (
    NoticeData,
    NotificationService,
    NotificationValidationError,
    OutcomeKeyConflictError,
)


def _notice(**overrides: object) -> NoticeData:
    defaults: dict[str, object] = {
        "kind": NoticeKind.N1,
        "event_id": 10,
        "subject": "Registration confirmed",
        "body": "You are registered.",
    }
    defaults.update(overrides)
    return NoticeData(**defaults)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("outcome_key", "notice"),
    [
        ("   ", _notice()),
        ("k:1", _notice(subject="   ")),
        ("k:2", _notice(body="")),
        ("k:3", _notice(event_id=None)),
        ("k:4", _notice(kind=NoticeKind.N8)),
        ("k:5", _notice(kind=NoticeKind.N9, event_id=None)),
        ("k:6", _notice(kind="N1")),
        ("k:7", _notice(kind="N8")),
    ],
)
def test_record_outcome_rejects_invalid_inputs(outcome_key: str, notice: NoticeData) -> None:
    repo = Mock()
    service = NotificationService(repo)
    with pytest.raises(NotificationValidationError) as caught:
        service.record_outcome(Mock(), outcome_key, {1}, notice)
    assert caught.value.status_code == 422
    repo.insert_message_if_absent.assert_not_called()


def test_record_outcome_empty_recipients_is_noop() -> None:
    repo = Mock()
    service = NotificationService(repo)
    service.record_outcome(Mock(), "participation:1:1:1:N1", [], _notice())
    repo.insert_message_if_absent.assert_not_called()
    repo.insert_recipients_ignore_duplicates.assert_not_called()


def test_record_outcome_deduplicates_recipients_and_accepts_positional_or_keyword_args() -> None:
    tx = Mock()
    repo = Mock()
    repo.insert_message_if_absent.return_value = SimpleNamespace(
        id=42,
        outcome_key="event_cancel:10",
        kind=NoticeKind.N4.value,
        event_id=10,
        sender_id=None,
        subject="Event cancelled",
        body="Cancelled by organizer.",
    )
    service = NotificationService(repo)
    notice = _notice(kind=NoticeKind.N4, subject="Event cancelled", body="Cancelled by organizer.")
    service.record_outcome(tx, outcome_key="event_cancel:10", recipients=[5, 5, 7], notice=notice)
    repo.insert_recipients_ignore_duplicates.assert_called_once_with(tx, 42, {5, 7})


@pytest.mark.parametrize(
    "overrides",
    [
        {"kind": NoticeKind.N2},
        {"event_id": 99},
        {"subject": "Different subject"},
        {"body": "Different body"},
    ],
)
def test_record_outcome_raises_conflict_on_payload_mismatch(overrides: dict[str, object]) -> None:
    tx = Mock()
    repo = Mock()
    repo.insert_message_if_absent.return_value = SimpleNamespace(
        id=42,
        outcome_key="participation:1:1:1:N1",
        kind=NoticeKind.N1.value,
        event_id=10,
        sender_id=None,
        subject="Original subject",
        body="Original body",
    )
    service = NotificationService(repo)
    payload: dict[str, object] = {
        "subject": "Original subject",
        "body": "Original body",
        **overrides,
    }
    requested = _notice(**payload)
    with pytest.raises(OutcomeKeyConflictError) as caught:
        service.record_outcome(tx, "participation:1:1:1:N1", {1}, requested)
    assert caught.value.status_code == 409
    assert caught.value.code == "outcome_key_conflict"
    repo.insert_recipients_ignore_duplicates.assert_not_called()
