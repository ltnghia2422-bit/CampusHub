"""Asynchronous post-commit email delivery for notifications (F06-EXT, FR-44 / N11).

Email delivery is strictly best-effort and runs only after the PostgreSQL transaction
commits successfully. Provider errors or timeouts are logged safely and never roll back
or delay the main business transaction (BR-11, FR-44.1).
"""

import json
import logging
import smtplib
from collections.abc import AsyncIterator, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from email.message import EmailMessage
from functools import lru_cache
from typing import Literal, Protocol, cast
from urllib import request as urllib_request
from urllib.parse import urlparse

from fastapi import BackgroundTasks
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings
from sqlalchemy import event
from sqlalchemy.orm import Session

from app.models.participation import NoticeKind

logger = logging.getLogger(__name__)

# PA2 FR-44: email copies apply to eligible in-app notifications N1-N9.
EMAIL_ELIGIBLE_KINDS: frozenset[NoticeKind] = frozenset(
    {
        NoticeKind.N1,
        NoticeKind.N2,
        NoticeKind.N3,
        NoticeKind.N4,
        NoticeKind.N5,
        NoticeKind.N6,
        NoticeKind.N7,
        NoticeKind.N8,
        NoticeKind.N9,
    }
)

_PENDING_BATCHES_KEY = "_f06_ext_pending_email_batches"
_HOOKS_ATTACHED_KEY = "_f06_ext_email_hooks_attached"

_current_background_tasks: ContextVar[BackgroundTasks | None] = ContextVar(
    "campushub_email_background_tasks", default=None
)


@dataclass(frozen=True)
class EmailCopy:
    """One email copy ready for post-commit asynchronous dispatch."""

    to_email: str
    subject: str
    body: str
    kind: NoticeKind
    event_id: int | None = None


class EmailSender(Protocol):
    """Transport adapter for sending a single notification email copy."""

    def send(self, email: EmailCopy) -> None: ...


class NoopEmailSender:
    """Default sender when email notifications are disabled."""

    def send(self, email: EmailCopy) -> None:
        return None


class EmailSettings(BaseSettings):
    """Environment-driven settings for optional SMTP or Resend email delivery."""

    email_enabled: bool = False
    email_provider: Literal["disabled", "smtp", "resend"] = "disabled"
    email_from: str = "CampusHub <no-reply@campushub.local>"

    smtp_host: str | None = None
    smtp_port: int = Field(default=587, ge=1, le=65535)
    smtp_username: str | None = None
    smtp_password: SecretStr | None = None
    smtp_use_tls: bool = True
    smtp_timeout_seconds: float = Field(default=5.0, gt=0.0, le=30.0)

    resend_api_key: SecretStr | None = None
    resend_api_url: str = "https://api.resend.com/emails"
    resend_timeout_seconds: float = Field(default=5.0, gt=0.0, le=30.0)


@lru_cache
def get_email_settings() -> EmailSettings:
    """Load email configuration on demand; missing optional values default to disabled."""
    return EmailSettings()


class SmtpEmailSender:
    """Stdlib SMTP email sender with bounded socket timeout."""

    def __init__(
        self,
        *,
        host: str,
        port: int,
        sender_address: str,
        username: str | None = None,
        password: str | None = None,
        use_tls: bool = True,
        timeout_seconds: float = 5.0,
    ) -> None:
        self._host = host
        self._port = port
        self._sender_address = sender_address
        self._username = username
        self._password = password
        self._use_tls = use_tls
        self._timeout_seconds = timeout_seconds

    def send(self, email: EmailCopy) -> None:
        message = EmailMessage()
        message["From"] = self._sender_address
        message["To"] = email.to_email
        message["Subject"] = email.subject
        message.set_content(email.body)

        with smtplib.SMTP(self._host, self._port, timeout=self._timeout_seconds) as client:
            if self._use_tls:
                client.starttls()
            if self._username and self._password:
                client.login(self._username, self._password)
            client.send_message(message)


def _validate_resend_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme == "https" and parsed.netloc:
        return url
    if parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1"):
        return url
    raise ValueError("RESEND_API_URL must use https:// (or http://localhost for local testing).")


class ResendEmailSender:
    """HTTP email sender targeting Resend's REST API without extra dependencies."""

    def __init__(
        self,
        *,
        api_key: str,
        sender_address: str,
        api_url: str = "https://api.resend.com/emails",
        timeout_seconds: float = 5.0,
    ) -> None:
        self._api_key = api_key
        self._sender_address = sender_address
        self._api_url = _validate_resend_url(api_url)
        self._timeout_seconds = timeout_seconds

    def send(self, email: EmailCopy) -> None:
        payload = json.dumps(
            {
                "from": self._sender_address,
                "to": [email.to_email],
                "subject": email.subject,
                "text": email.body,
            }
        ).encode("utf-8")
        req = urllib_request.Request(  # noqa: S310
            self._api_url,
            data=payload,
            method="POST",
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            },
        )
        with urllib_request.urlopen(req, timeout=self._timeout_seconds) as response:  # noqa: S310
            if response.status >= 400:
                raise RuntimeError(f"Resend API returned HTTP {response.status}")


def build_email_sender(settings: EmailSettings | None = None) -> EmailSender:
    """Create the configured EmailSender, degrading cleanly to NoopEmailSender."""
    cfg = settings if settings is not None else get_email_settings()
    if not cfg.email_enabled or cfg.email_provider == "disabled":
        return NoopEmailSender()

    if cfg.email_provider == "smtp":
        if not cfg.smtp_host or not cfg.smtp_host.strip():
            logger.warning("EMAIL_PROVIDER=smtp but SMTP_HOST is unset; email delivery disabled.")
            return NoopEmailSender()
        return SmtpEmailSender(
            host=cfg.smtp_host.strip(),
            port=cfg.smtp_port,
            sender_address=cfg.email_from,
            username=cfg.smtp_username,
            password=None if cfg.smtp_password is None else cfg.smtp_password.get_secret_value(),
            use_tls=cfg.smtp_use_tls,
            timeout_seconds=cfg.smtp_timeout_seconds,
        )

    if cfg.email_provider == "resend":
        api_key = None if cfg.resend_api_key is None else cfg.resend_api_key.get_secret_value()
        if not api_key or not api_key.strip():
            logger.warning(
                "EMAIL_PROVIDER=resend but RESEND_API_KEY is unset; email delivery disabled."
            )
            return NoopEmailSender()
        try:
            return ResendEmailSender(
                api_key=api_key.strip(),
                sender_address=cfg.email_from,
                api_url=cfg.resend_api_url,
                timeout_seconds=cfg.resend_timeout_seconds,
            )
        except ValueError:
            logger.warning("Invalid RESEND_API_URL configured; email delivery disabled.")
            return NoopEmailSender()

    return NoopEmailSender()


def get_email_sender() -> EmailSender:
    """FastAPI dependency provider for the notification email sender."""
    return build_email_sender()


def safe_deliver_emails(sender: EmailSender, copies: tuple[EmailCopy, ...]) -> None:
    """Deliver email copies best-effort; never raise to caller or background runner."""
    for copy in copies:
        try:
            sender.send(copy)
        except Exception as exc:
            logger.warning(
                "Email notification delivery failed (kind=%s, event_id=%s, error=%s)",
                copy.kind.value,
                copy.event_id,
                type(exc).__name__,
            )


@contextmanager
def bind_email_background_tasks(background_tasks: BackgroundTasks) -> Iterator[None]:
    """Bind a BackgroundTasks collector in the current context (for tests / sync scopes)."""
    token = _current_background_tasks.set(background_tasks)
    try:
        yield
    finally:
        _current_background_tasks.reset(token)


async def attach_email_background_tasks(background_tasks: BackgroundTasks) -> AsyncIterator[None]:
    """FastAPI app-level async dependency binding BackgroundTasks in the request context."""
    token = _current_background_tasks.set(background_tasks)
    try:
        yield
    finally:
        _current_background_tasks.reset(token)


def _dispatch_after_commit(session: Session) -> None:
    batches = cast(
        list[tuple[EmailSender, tuple[EmailCopy, ...]]],
        session.info.pop(_PENDING_BATCHES_KEY, []),
    )
    if not batches:
        return
    tasks = _current_background_tasks.get()
    for sender, copies in batches:
        if tasks is not None:
            tasks.add_task(safe_deliver_emails, sender, copies)
        else:
            safe_deliver_emails(sender, copies)


def _discard_after_rollback(session: Session) -> None:
    session.info.pop(_PENDING_BATCHES_KEY, None)


def stage_post_commit_emails(
    session: Session,
    sender: EmailSender,
    copies: list[EmailCopy],
) -> None:
    """Attach email copies to an open SQLAlchemy session to run only after commit."""
    if not copies or isinstance(sender, NoopEmailSender):
        return
    batches = cast(
        list[tuple[EmailSender, tuple[EmailCopy, ...]]],
        session.info.setdefault(_PENDING_BATCHES_KEY, []),
    )
    batches.append((sender, tuple(copies)))

    if not session.info.get(_HOOKS_ATTACHED_KEY):
        event.listen(session, "after_commit", _dispatch_after_commit)
        event.listen(session, "after_rollback", _discard_after_rollback)
        session.info[_HOOKS_ATTACHED_KEY] = True
