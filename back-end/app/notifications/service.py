"""Business rules for notifications; the only entry point other modules may use."""

from collections.abc import Collection
from dataclasses import dataclass
from http import HTTPStatus
from uuid import uuid4

from app.auth.principal import Principal
from app.auth.service import IdentityService
from app.core.clock import Clock
from app.core.errors import AppError, ConflictError, ForbiddenError, NotFoundError
from app.core.store import SQLAlchemyStore, Tx, transaction
from app.models.identity import AccountStatus
from app.models.participation import NoticeKind, Notification, NotificationMessage
from app.notifications.repository import NotificationRepository
from app.notifications.schemas import (
    MAX_IDEMPOTENCY_KEY_LENGTH,
    FollowedOrganizerItem,
    FollowingListResponse,
    FollowStatusResponse,
    MarkAllReadResponse,
    NotificationInboxResponse,
    NotificationItemResponse,
    SendNoticeResponse,
    normalize_custom_body,
    normalize_custom_subject,
)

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


def _to_item(delivery: Notification, message: NotificationMessage) -> NotificationItemResponse:
    return NotificationItemResponse.of(
        notification_id=delivery.id,
        kind=NoticeKind(message.kind),
        event_id=message.event_id,
        subject=message.subject,
        body=message.body,
        created_at=message.created_at,
        read_at=delivery.read_at,
    )


def _normalize_custom_notice(subject: str, body: str) -> tuple[str, str]:
    try:
        return normalize_custom_subject(subject), normalize_custom_body(body)
    except ValueError as exc:
        raise NotificationValidationError(str(exc)) from exc


def _normalize_idempotency_key(idempotency_key: str | None) -> str | None:
    if idempotency_key is None:
        return None
    cleaned = idempotency_key.strip()
    if not cleaned:
        raise NotificationValidationError("Idempotency-Key must not be blank.")
    if len(cleaned) > MAX_IDEMPOTENCY_KEY_LENGTH:
        raise NotificationValidationError(
            f"Idempotency-Key must be at most {MAX_IDEMPOTENCY_KEY_LENGTH} characters."
        )
    return cleaned


def _assert_same_message_payload(
    stored: NotificationMessage,
    *,
    kind: NoticeKind,
    event_id: int | None,
    sender_id: int | None,
    subject: str,
    body: str,
) -> None:
    stored_payload = (
        stored.kind,
        stored.event_id,
        stored.sender_id,
        stored.subject,
        stored.body,
    )
    requested_payload = (
        kind.value,
        event_id,
        sender_id,
        subject,
        body,
    )
    if stored_payload != requested_payload:
        raise OutcomeKeyConflictError(
            "Outcome key already exists with a different notification payload."
        )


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
        _assert_same_message_payload(
            stored,
            kind=notice.kind,
            event_id=notice.event_id,
            sender_id=None,
            subject=notice.subject,
            body=notice.body,
        )

        self._repo.insert_recipients_ignore_duplicates(tx, stored.id, recipient_ids)

    def eligible_follower_ids(self, tx: Tx, organizer_id: int) -> set[int]:
        """Return Active followers with a verified MSSV for first-publish N7 (PA3 §4.3.8)."""
        return self._repo.eligible_follower_ids(tx, organizer_id)


class NotificationApplicationService:
    """Unit-of-work application service for F06 HTTP endpoints (CH-402..405)."""

    def __init__(
        self,
        store: SQLAlchemyStore,
        repo: NotificationRepository,
        identity: IdentityService,
        clock: Clock,
    ) -> None:
        self._store = store
        self._repo = repo
        self._identity = identity
        self._clock = clock

    def inbox(
        self,
        principal: Principal,
        *,
        page: int = 1,
        page_size: int = 20,
    ) -> NotificationInboxResponse:
        """UC-14: personal inbox ordered newest-first with unread count."""
        offset = (page - 1) * page_size
        with transaction(self._store) as tx:
            self._identity.require_active(tx, principal)
            rows, total, unread = self._repo.inbox_page(
                tx, principal.user_id, offset=offset, limit=page_size
            )
            items = [_to_item(delivery, message) for delivery, message in rows]
        return NotificationInboxResponse(
            items=items,
            unread_count=unread,
            total=total,
            page=page,
            page_size=page_size,
        )

    def mark_read(
        self,
        principal: Principal,
        notification_id: int,
    ) -> NotificationItemResponse:
        """UC-14: mark one own notification read (atomic, idempotent, hides others with 404)."""
        with transaction(self._store) as tx:
            self._identity.require_active(tx, principal)
            found = self._repo.mark_read_for_recipient(
                tx, notification_id, principal.user_id, self._clock.now()
            )
            if found is None:
                raise NotFoundError("Notification not found.")
            delivery, message = found
            return _to_item(delivery, message)

    def mark_all_read(self, principal: Principal) -> MarkAllReadResponse:
        """UC-14: mark every currently unread notification for the caller read."""
        with transaction(self._store) as tx:
            self._identity.require_active(tx, principal)
            updated = self._repo.mark_all_read(tx, principal.user_id, self._clock.now())
        return MarkAllReadResponse(updated_count=updated)

    def send_to_participants(
        self,
        principal: Principal,
        event_id: int,
        subject: str,
        body: str,
        *,
        idempotency_key: str | None = None,
    ) -> SendNoticeResponse:
        """UC-15 (FR-39, FR-42, BR-20): Organizer custom notice N8 to Registered participants."""
        clean_subject, clean_body = _normalize_custom_notice(subject, body)
        clean_key = _normalize_idempotency_key(idempotency_key)
        with transaction(self._store) as tx:
            self._identity.require_organizer(tx, principal)
            event = self._repo.lock_event(tx, event_id)
            if event is None:
                raise NotFoundError("Event not found.")
            self._identity.require_owner(tx, principal, event.owner_id)
            outcome_key = (
                f"custom:N8:{event.id}:{principal.user_id}:{clean_key}"
                if clean_key is not None
                else f"custom:N8:{event.id}:{uuid4()}"
            )
            if clean_key is not None:
                existing = self._repo.find_message_by_outcome_key(tx, outcome_key)
                if existing is not None:
                    _assert_same_message_payload(
                        existing,
                        kind=NoticeKind.N8,
                        event_id=event.id,
                        sender_id=principal.user_id,
                        subject=clean_subject,
                        body=clean_body,
                    )
                    count = self._repo.count_deliveries_for_message(tx, existing.id)
                    return SendNoticeResponse(recipient_count=count)
            recipient_ids = self._repo.registered_participant_ids(tx, event.id)
            if not recipient_ids:
                raise ConflictError(
                    "No registered participants to notify.",
                    code="no_recipients",
                )
            message, created = self._repo.insert_message_with_created_flag(
                tx,
                outcome_key=outcome_key,
                kind=NoticeKind.N8,
                event_id=event.id,
                sender_id=principal.user_id,
                subject=clean_subject,
                body=clean_body,
                created_at=self._clock.now(),
            )
            if not created:
                _assert_same_message_payload(
                    message,
                    kind=NoticeKind.N8,
                    event_id=event.id,
                    sender_id=principal.user_id,
                    subject=clean_subject,
                    body=clean_body,
                )
                count = self._repo.count_deliveries_for_message(tx, message.id)
                return SendNoticeResponse(recipient_count=count)
            self._repo.insert_recipients_ignore_duplicates(tx, message.id, recipient_ids)
        return SendNoticeResponse(recipient_count=len(recipient_ids))

    def broadcast(
        self,
        principal: Principal,
        subject: str,
        body: str,
        *,
        idempotency_key: str | None = None,
    ) -> SendNoticeResponse:
        """UC-16 (FR-40, FR-42): Admin system-wide broadcast N9 to all Active accounts."""
        clean_subject, clean_body = _normalize_custom_notice(subject, body)
        clean_key = _normalize_idempotency_key(idempotency_key)
        with transaction(self._store) as tx:
            self._identity.require_admin(tx, principal)
            outcome_key = (
                f"broadcast:N9:{principal.user_id}:{clean_key}"
                if clean_key is not None
                else f"broadcast:N9:{uuid4()}"
            )
            if clean_key is not None:
                existing = self._repo.find_message_by_outcome_key(tx, outcome_key)
                if existing is not None:
                    _assert_same_message_payload(
                        existing,
                        kind=NoticeKind.N9,
                        event_id=None,
                        sender_id=principal.user_id,
                        subject=clean_subject,
                        body=clean_body,
                    )
                    count = self._repo.count_deliveries_for_message(tx, existing.id)
                    return SendNoticeResponse(recipient_count=count)
            recipient_ids = self._repo.active_user_ids(tx)
            if not recipient_ids:
                return SendNoticeResponse(recipient_count=0)
            message, created = self._repo.insert_message_with_created_flag(
                tx,
                outcome_key=outcome_key,
                kind=NoticeKind.N9,
                event_id=None,
                sender_id=principal.user_id,
                subject=clean_subject,
                body=clean_body,
                created_at=self._clock.now(),
            )
            if not created:
                _assert_same_message_payload(
                    message,
                    kind=NoticeKind.N9,
                    event_id=None,
                    sender_id=principal.user_id,
                    subject=clean_subject,
                    body=clean_body,
                )
                count = self._repo.count_deliveries_for_message(tx, message.id)
                return SendNoticeResponse(recipient_count=count)
            self._repo.insert_recipients_ignore_duplicates(tx, message.id, recipient_ids)
        return SendNoticeResponse(recipient_count=len(recipient_ids))

    def set_following(
        self,
        principal: Principal,
        organizer_id: int,
        *,
        following: bool,
    ) -> FollowStatusResponse:
        """UC-23 (FR-53, BR-16): Student with verified MSSV follows/unfollows an Organizer."""
        with transaction(self._store) as tx:
            account = self._identity.require_active(tx, principal)
            if account.mssv is None:
                raise ForbiddenError(
                    "Only eligible students with a verified MSSV can follow organizers."
                )
            if following:
                target = self._repo.find_user(tx, organizer_id)
                if target is None:
                    raise NotFoundError("Organizer not found.")
                if target.status != AccountStatus.ACTIVE.value or not target.organizer_enabled:
                    raise ConflictError(
                        "Target account is not an active organizer.",
                        code="organizer_unavailable",
                    )
                self._repo.add_follow_if_absent(
                    tx, principal.user_id, organizer_id, self._clock.now()
                )
            else:
                self._repo.remove_follow(tx, principal.user_id, organizer_id)
        return FollowStatusResponse(organizer_id=organizer_id, following=following)

    def list_following(self, principal: Principal) -> FollowingListResponse:
        """UC-23: list Organizers followed by the current eligible Student."""
        with transaction(self._store) as tx:
            account = self._identity.require_active(tx, principal)
            if account.mssv is None:
                raise ForbiddenError(
                    "Only eligible students with a verified MSSV can view followed organizers."
                )
            rows = self._repo.list_following(tx, principal.user_id)
            items = [
                FollowedOrganizerItem.of(
                    organizer_id=user.id,
                    full_name=user.full_name,
                    followed_at=followed_at,
                )
                for user, followed_at in rows
            ]
        return FollowingListResponse(items=items)


def build_notification_service() -> NotificationService:
    """Build the transactional notification service for dependency injection (#22, #108)."""
    return NotificationService(NotificationRepository())
