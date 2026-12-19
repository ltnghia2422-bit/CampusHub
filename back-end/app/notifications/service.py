"""Business rules for notifications; the only entry point other modules may use."""

from collections.abc import Collection
from dataclasses import dataclass
from http import HTTPStatus

from app.core.errors import AppError, ConflictError
from app.core.store import Tx
from app.models.participation import NoticeKind
from app.notifications.repository import NotificationRepository

_AUTOMATIC_KINDS: frozenset[NoticeKind] = frozenset(
    {
        NoticeKind.N1,
        NoticeKind.N2,
        NoticeKind.N3,
        NoticeKind.N4,
        NoticeKind.N5,
        NoticeKind.N6,
        NoticeKind.N7,
        NoticeKind.PENDING_FULL_FAILURE,
    }
)


@dataclass(frozen=True)
class NoticeData:
    kind: NoticeKind
    subject: str
    body: str
    event_id: int | None = None


class NotificationValidationError(AppError):
    """Raised when notification inputs violate automatic notice invariants."""

    status_code: int = HTTPStatus.UNPROCESSABLE_ENTITY
    code: str = "validation_error"


class OutcomeKeyConflictError(ConflictError):
    """Raised when an existing ``outcome_key`` is reused with a different payload."""

    code: str = "outcome_key_conflict"


class NotificationService:
    """Transactional notification service (PA3 CMP-05, ADR-002)."""

    def __init__(self, repo: NotificationRepository) -> None:
        self._repo = repo

    def record_outcome(
        self,
        tx: Tx,
        outcome_key: str,
        recipients: Collection[int],
        notice: NoticeData,
    ) -> None:
        """Record an automatic notification inside the caller's open transaction.

        Never commits or rolls back ``tx``. Reusing the same ``outcome_key`` with an
        identical payload is idempotent; reusing it with a different payload raises
        ``OutcomeKeyConflictError`` so the caller rolls back the transaction.
        """
        if not outcome_key.strip():
            raise NotificationValidationError("Outcome key must not be blank.")
        if not notice.subject.strip():
            raise NotificationValidationError("Notification subject must not be blank.")
        if not notice.body.strip():
            raise NotificationValidationError("Notification body must not be blank.")
        if not isinstance(notice.kind, NoticeKind) or notice.kind not in _AUTOMATIC_KINDS:
            raise NotificationValidationError(
                f"Notice kind {notice.kind!r} is not an automatic outcome."
            )
        if notice.event_id is None:
            raise NotificationValidationError("Automatic notifications require an event_id.")

        recipient_ids = set(recipients)
        if not recipient_ids:
            return

        stored = self._repo.insert_message_if_absent(
            tx,
            outcome_key=outcome_key,
            kind=notice.kind,
            event_id=notice.event_id,
            sender_id=None,
            subject=notice.subject,
            body=notice.body,
        )
        stored_payload = (
            stored.kind,
            stored.event_id,
            stored.sender_id,
            stored.subject,
            stored.body,
        )
        requested_payload = (
            notice.kind.value,
            notice.event_id,
            None,
            notice.subject,
            notice.body,
        )
        if stored_payload != requested_payload:
            raise OutcomeKeyConflictError(
                "Outcome key already exists with a different notification payload."
            )

        self._repo.insert_recipients_ignore_duplicates(tx, stored.id, recipient_ids)


def build_notification_service() -> NotificationService:
    """Build the transactional notification service for dependency injection (#22, #108)."""
    return NotificationService(NotificationRepository())
