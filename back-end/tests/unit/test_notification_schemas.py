"""Unit tests for F06 notification Pydantic schemas (CH-402..405)."""

from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from app.auth.principal import Principal
from app.core.clock import FixedClock
from app.models.participation import NoticeKind
from app.notifications.schemas import (
    MAX_IDEMPOTENCY_KEY_LENGTH,
    CustomNoticeRequest,
    FollowRequest,
    NotificationItemResponse,
)
from app.notifications.service import NotificationApplicationService, NotificationValidationError


def test_custom_notice_request_trims_and_enforces_exact_length_limits() -> None:
    req = CustomNoticeRequest(subject="  " + "a" * 120 + "  ", body="  " + "b" * 2000 + "  ")
    assert req.subject == "a" * 120
    assert req.body == "b" * 2000

    for bad_payload in (
        {"subject": "   ", "body": "ok"},
        {"subject": "ok", "body": "   "},
        {"subject": "a" * 121, "body": "ok"},
        {"subject": "ok", "body": "b" * 2001},
        {"subject": "ok", "body": "ok", "extra": 1},
    ):
        with pytest.raises(ValidationError):
            CustomNoticeRequest.model_validate(bad_payload)


def test_follow_request_requires_strict_bool_and_forbids_extra() -> None:
    assert FollowRequest.model_validate({"following": True}).following is True
    assert FollowRequest.model_validate({"following": False}).following is False
    for bad in ({"following": "true"}, {"following": 1}, {"following": True, "x": 1}):
        with pytest.raises(ValidationError):
            FollowRequest.model_validate(bad)


def test_notification_item_serializes_camel_case_and_ho_chi_minh_timezone() -> None:
    created = datetime(2026, 6, 1, 2, 0, tzinfo=UTC)
    read = datetime(2026, 6, 1, 3, 30, tzinfo=UTC)
    item = NotificationItemResponse.of(
        notification_id=7,
        kind=NoticeKind.N1,
        event_id=99,
        subject="Confirmed",
        body="Registered",
        created_at=created,
        read_at=read,
    )
    dumped = item.model_dump(by_alias=True, mode="json")
    assert dumped["id"] == 7
    assert dumped["kind"] == "N1"
    assert dumped["eventId"] == 99
    assert dumped["isRead"] is True
    assert dumped["createdAt"].endswith("+07:00")
    assert dumped["readAt"].endswith("+07:00")


@pytest.mark.parametrize(
    ("subject", "body", "key"),
    [
        ("   ", "Valid body", None),
        ("a" * 121, "Valid body", None),
        ("Valid subject", "   ", None),
        ("Valid subject", "b" * 2001, None),
        ("Valid subject", "Valid body", "   "),
        ("Valid subject", "Valid body", "k" * (MAX_IDEMPOTENCY_KEY_LENGTH + 1)),
    ],
)
def test_application_service_validates_custom_notice_and_idempotency_key(
    subject: str,
    body: str,
    key: str | None,
) -> None:
    store = Mock()
    clock = FixedClock(datetime(2026, 6, 1, tzinfo=UTC))
    service = NotificationApplicationService(store, Mock(), Mock(), clock)
    principal = Principal(1, "tok", datetime(2026, 6, 2, tzinfo=UTC))

    with pytest.raises(NotificationValidationError) as n8_err:
        service.send_to_participants(principal, 10, subject, body, idempotency_key=key)
    assert n8_err.value.status_code == 422

    with pytest.raises(NotificationValidationError) as n9_err:
        service.broadcast(principal, subject, body, idempotency_key=key)
    assert n9_err.value.status_code == 422
    store.begin.assert_not_called()
