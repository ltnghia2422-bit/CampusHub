"""Pydantic request/response schemas for notifications (JSON is camelCase)."""

from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, StrictBool, StrictStr
from pydantic.alias_generators import to_camel

from app.core.clock import APP_TIMEZONE
from app.models.participation import NoticeKind

MAX_CUSTOM_SUBJECT_LENGTH = 120
MAX_CUSTOM_BODY_LENGTH = 2000
MAX_IDEMPOTENCY_KEY_LENGTH = 128


def normalize_custom_subject(value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Subject must not be blank.")
    if len(cleaned) > MAX_CUSTOM_SUBJECT_LENGTH:
        raise ValueError(f"Subject must be at most {MAX_CUSTOM_SUBJECT_LENGTH} characters.")
    return cleaned


def normalize_custom_body(value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Body must not be blank.")
    if len(cleaned) > MAX_CUSTOM_BODY_LENGTH:
        raise ValueError(f"Body must be at most {MAX_CUSTOM_BODY_LENGTH} characters.")
    return cleaned


class Schema(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        extra="forbid",
        from_attributes=True,
    )


class NotificationItemResponse(Schema):
    id: int
    kind: NoticeKind
    event_id: int | None
    subject: str
    body: str
    created_at: datetime
    read_at: datetime | None
    is_read: bool

    @classmethod
    def of(
        cls,
        *,
        notification_id: int,
        kind: NoticeKind,
        event_id: int | None,
        subject: str,
        body: str,
        created_at: datetime,
        read_at: datetime | None,
    ) -> "NotificationItemResponse":
        return cls(
            id=notification_id,
            kind=kind,
            event_id=event_id,
            subject=subject,
            body=body,
            created_at=created_at.astimezone(APP_TIMEZONE),
            read_at=None if read_at is None else read_at.astimezone(APP_TIMEZONE),
            is_read=read_at is not None,
        )


class NotificationInboxResponse(Schema):
    items: list[NotificationItemResponse]
    unread_count: int
    total: int
    page: int
    page_size: int


class MarkAllReadResponse(Schema):
    updated_count: int


class CustomNoticeRequest(Schema):
    subject: Annotated[StrictStr, AfterValidator(normalize_custom_subject)]
    body: Annotated[StrictStr, AfterValidator(normalize_custom_body)]


class SendNoticeResponse(Schema):
    recipient_count: int


class FollowRequest(Schema):
    following: StrictBool


class FollowStatusResponse(Schema):
    organizer_id: int
    following: bool


class FollowedOrganizerItem(Schema):
    organizer_id: int
    full_name: str
    followed_at: datetime

    @classmethod
    def of(
        cls, *, organizer_id: int, full_name: str, followed_at: datetime
    ) -> "FollowedOrganizerItem":
        return cls(
            organizer_id=organizer_id,
            full_name=full_name,
            followed_at=followed_at.astimezone(APP_TIMEZONE),
        )


class FollowingListResponse(Schema):
    items: list[FollowedOrganizerItem]


class NotificationPreferencesResponse(Schema):
    email_notifications_enabled: bool


class UpdateNotificationPreferencesRequest(Schema):
    email_notifications_enabled: StrictBool
