"""Unit tests for F06-EXT asynchronous email notification copies (FR-44, FR-44.1 / N11)."""

import json
from datetime import UTC, datetime
from typing import Any
from unittest.mock import MagicMock, patch

import pytest
from fastapi import BackgroundTasks
from pydantic import SecretStr, ValidationError
from sqlalchemy import event

from app.core.clock import FixedClock
from app.core.store import Tx
from app.models.participation import NoticeKind, NotificationMessage
from app.notifications.email import (
    EmailCopy,
    EmailSettings,
    NoopEmailSender,
    ResendEmailSender,
    SmtpEmailSender,
    bind_email_background_tasks,
    build_email_sender,
    safe_deliver_emails,
    stage_post_commit_emails,
)
from app.notifications.schemas import (
    NotificationPreferencesResponse,
    UpdateNotificationPreferencesRequest,
)
from app.notifications.service import NoticeData, NotificationService


class _FakeSession:
    """Minimal session stub that records SQLAlchemy after_commit / after_rollback listeners."""

    def __init__(self) -> None:
        self.info: dict[str, Any] = {}
        self._listeners: dict[str, list[Any]] = {"after_commit": [], "after_rollback": []}

    def trigger_commit(self) -> None:
        for fn in list(self._listeners["after_commit"]):
            fn(self)

    def trigger_rollback(self) -> None:
        for fn in list(self._listeners["after_rollback"]):
            fn(self)


class _RecordingSender:
    def __init__(self, *, fail_with: Exception | None = None) -> None:
        self.sent: list[EmailCopy] = []
        self._fail_with = fail_with

    def send(self, email: EmailCopy) -> None:
        self.sent.append(email)
        if self._fail_with is not None:
            raise self._fail_with


def _patch_session_listen(monkeypatch: pytest.MonkeyPatch) -> None:
    def _fake_listen(target: Any, identifier: str, fn: Any) -> None:
        target._listeners[identifier].append(fn)

    monkeypatch.setattr(event, "listen", _fake_listen)


def test_build_email_sender_defaults_to_noop_and_degrades_safely() -> None:
    assert isinstance(build_email_sender(EmailSettings()), NoopEmailSender)
    assert isinstance(
        build_email_sender(EmailSettings(email_enabled=True, email_provider="smtp")),
        NoopEmailSender,
    )
    assert isinstance(
        build_email_sender(EmailSettings(email_enabled=True, email_provider="resend")),
        NoopEmailSender,
    )
    assert isinstance(
        build_email_sender(
            EmailSettings(
                email_enabled=True,
                email_provider="resend",
                resend_api_key=SecretStr("re_test_key"),
                resend_api_url="http://evil.example/emails",
            )
        ),
        NoopEmailSender,
    )


def test_build_email_sender_constructs_smtp_and_resend() -> None:
    smtp_sender = build_email_sender(
        EmailSettings(
            email_enabled=True,
            email_provider="smtp",
            smtp_host="smtp.example.org",
            smtp_port=587,
            smtp_username="mailer",
            smtp_password=SecretStr("secret-pass"),
        )
    )
    assert isinstance(smtp_sender, SmtpEmailSender)

    resend_sender = build_email_sender(
        EmailSettings(
            email_enabled=True,
            email_provider="resend",
            resend_api_key=SecretStr("re_live_123"),
        )
    )
    assert isinstance(resend_sender, ResendEmailSender)


def test_smtp_email_sender_uses_tls_login_and_timeout() -> None:
    sender = SmtpEmailSender(
        host="smtp.example.org",
        port=587,
        sender_address="CampusHub <no-reply@campushub.local>",
        username="user",
        password="pw",  # noqa: S106
        use_tls=True,
        timeout_seconds=3.5,
    )
    copy = EmailCopy(
        to_email="student@example.edu",
        subject="Seat confirmed",
        body="You are registered.",
        kind=NoticeKind.N1,
        event_id=7,
    )
    with patch("app.notifications.email.smtplib.SMTP") as smtp_cls:
        client = smtp_cls.return_value.__enter__.return_value
        sender.send(copy)

    smtp_cls.assert_called_once_with("smtp.example.org", 587, timeout=3.5)
    client.starttls.assert_called_once()
    client.login.assert_called_once_with("user", "pw")
    client.send_message.assert_called_once()
    sent_message = client.send_message.call_args.args[0]
    assert sent_message["To"] == "student@example.edu"
    assert sent_message["Subject"] == "Seat confirmed"


def test_resend_email_sender_posts_json_and_validates_url() -> None:
    with pytest.raises(ValueError, match="https://"):
        ResendEmailSender(
            api_key="key",
            sender_address="CampusHub <no-reply@campushub.local>",
            api_url="http://remote.example/emails",
        )

    sender = ResendEmailSender(
        api_key="re_secret",
        sender_address="CampusHub <no-reply@campushub.local>",
        timeout_seconds=4.0,
    )
    copy = EmailCopy(
        to_email="student@example.edu",
        subject="Event updated",
        body="Room changed.",
        kind=NoticeKind.N3,
        event_id=9,
    )
    mock_resp = MagicMock()
    mock_resp.status = 200
    mock_resp.__enter__.return_value = mock_resp

    with patch("app.notifications.email.urllib_request.urlopen", return_value=mock_resp) as open_fn:
        sender.send(copy)

    req = open_fn.call_args.args[0]
    assert req.full_url == "https://api.resend.com/emails"
    assert req.get_header("Authorization") == "Bearer re_secret"
    assert json.loads(req.data.decode("utf-8")) == {
        "from": "CampusHub <no-reply@campushub.local>",
        "to": ["student@example.edu"],
        "subject": "Event updated",
        "text": "Room changed.",
    }
    assert open_fn.call_args.kwargs["timeout"] == 4.0


def test_safe_deliver_emails_swallows_smtp_timeout_and_continues() -> None:
    attempts: list[str] = []

    class _FlakySender:
        def send(self, email: EmailCopy) -> None:
            attempts.append(email.to_email)
            if email.to_email == "first@example.edu":
                raise TimeoutError("SMTP server timed out")

    copies = (
        EmailCopy("first@example.edu", "Sub", "Body", NoticeKind.N1, 1),
        EmailCopy("second@example.edu", "Sub", "Body", NoticeKind.N1, 1),
    )

    safe_deliver_emails(_FlakySender(), copies)

    assert attempts == ["first@example.edu", "second@example.edu"]


def test_stage_post_commit_schedules_background_task_only_after_commit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_session_listen(monkeypatch)
    session = _FakeSession()
    sender = _RecordingSender(fail_with=TimeoutError("SMTP timeout"))
    tasks = BackgroundTasks()
    copy = EmailCopy("a@example.edu", "Hi", "Body", NoticeKind.N1, 1)

    with bind_email_background_tasks(tasks):
        stage_post_commit_emails(session, sender, [copy])  # type: ignore[arg-type]
        assert len(tasks.tasks) == 0
        assert sender.sent == []

        session.trigger_commit()
        assert len(tasks.tasks) == 1
        assert sender.sent == []

    # Running FastAPI BackgroundTasks executes delivery safely without raising on timeout.
    for task in tasks.tasks:
        task.func(*task.args, **task.kwargs)
    assert sender.sent == [copy]


def test_stage_post_commit_discards_emails_on_rollback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_session_listen(monkeypatch)
    session = _FakeSession()
    sender = _RecordingSender()
    tasks = BackgroundTasks()
    copy = EmailCopy("a@example.edu", "Hi", "Body", NoticeKind.N5, 1)

    with bind_email_background_tasks(tasks):
        stage_post_commit_emails(session, sender, [copy])  # type: ignore[arg-type]
        session.trigger_rollback()
        session.trigger_commit()
        assert len(tasks.tasks) == 0
        assert sender.sent == []


def test_record_outcome_only_emails_new_eligible_n1_to_n9_and_skips_noop(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_session_listen(monkeypatch)
    session = _FakeSession()
    tx = Tx(session)  # type: ignore[arg-type]
    repo = MagicMock()
    stored = NotificationMessage(
        id=10,
        outcome_key="reg:1:N1",
        kind=NoticeKind.N1.value,
        event_id=5,
        sender_id=None,
        subject="Confirmed",
        body="Seat confirmed.",
        created_at=FixedClock(datetime(2026, 12, 20, 7, 0, tzinfo=UTC)).now(),
    )
    repo.insert_message_if_absent.return_value = stored

    # Noop sender never queries opted-in emails.
    noop_service = NotificationService(repo, email_sender=NoopEmailSender())
    noop_service.record_outcome(
        tx,
        "reg:1:N1",
        [101],
        NoticeData(kind=NoticeKind.N1, subject="Confirmed", body="Seat confirmed.", event_id=5),
    )
    repo.opted_in_recipient_emails.assert_not_called()

    # Active sender sends only for newly inserted IDs, and skips PendingFullFailure.
    sender = _RecordingSender()
    service = NotificationService(repo, email_sender=sender)
    repo.insert_recipients_returning_ids.return_value = []  # replay
    service.record_outcome(
        tx,
        "reg:1:N1",
        [101],
        NoticeData(kind=NoticeKind.N1, subject="Confirmed", body="Seat confirmed.", event_id=5),
    )
    repo.opted_in_recipient_emails.assert_not_called()

    pending_full = NotificationMessage(
        id=11,
        outcome_key="rel:1:PendingFullFailure",
        kind=NoticeKind.PENDING_FULL_FAILURE.value,
        event_id=5,
        sender_id=None,
        subject="Event full",
        body="No seats left.",
        created_at=datetime(2026, 12, 20, 7, 0, tzinfo=UTC),
    )
    repo.insert_message_if_absent.return_value = pending_full
    repo.insert_recipients_returning_ids.return_value = [101]
    service.record_outcome(
        tx,
        "rel:1:PendingFullFailure",
        [101],
        NoticeData(
            kind=NoticeKind.PENDING_FULL_FAILURE,
            subject="Event full",
            body="No seats left.",
            event_id=5,
        ),
    )
    repo.opted_in_recipient_emails.assert_not_called()


def test_notification_preference_schemas_enforce_strict_bool_and_camel_case() -> None:
    req = UpdateNotificationPreferencesRequest.model_validate({"emailNotificationsEnabled": False})
    assert req.email_notifications_enabled is False

    resp = NotificationPreferencesResponse(email_notifications_enabled=True)
    assert resp.model_dump(by_alias=True) == {"emailNotificationsEnabled": True}

    with pytest.raises(ValidationError):
        UpdateNotificationPreferencesRequest.model_validate({"emailNotificationsEnabled": "true"})

    with pytest.raises(ValidationError):
        UpdateNotificationPreferencesRequest.model_validate(
            {"emailNotificationsEnabled": True, "extraField": 1}
        )
