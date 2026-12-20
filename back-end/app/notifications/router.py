"""HTTP interface (CMP-01) for notifications: validate input and call the service."""

from typing import Annotated

from fastapi import APIRouter, Depends, Header, Path, Query

from app.auth.dependencies import get_current_principal, get_identity_service
from app.auth.principal import Principal
from app.auth.service import IdentityService
from app.core.clock import Clock, get_clock
from app.core.database import get_store
from app.core.errors import ErrorResponse
from app.core.store import SQLAlchemyStore
from app.notifications.email import EmailSender, get_email_sender
from app.notifications.repository import NotificationRepository
from app.notifications.schemas import (
    CustomNoticeRequest,
    FollowingListResponse,
    FollowRequest,
    FollowStatusResponse,
    MarkAllReadResponse,
    NotificationInboxResponse,
    NotificationItemResponse,
    NotificationPreferencesResponse,
    SendNoticeResponse,
    UpdateNotificationPreferencesRequest,
)
from app.notifications.service import NotificationApplicationService

router = APIRouter(
    prefix="/api/notifications",
    tags=["notifications"],
    responses={code: {"model": ErrorResponse} for code in (401, 403, 422)},
)


def get_notification_api_service(
    store: Annotated[SQLAlchemyStore, Depends(get_store)],
    identity: Annotated[IdentityService, Depends(get_identity_service)],
    clock: Annotated[Clock, Depends(get_clock)],
    email_sender: Annotated[EmailSender, Depends(get_email_sender)],
) -> NotificationApplicationService:
    return NotificationApplicationService(
        store,
        NotificationRepository(),
        identity,
        clock,
        email_sender=email_sender,
    )


NotificationApi = Annotated[NotificationApplicationService, Depends(get_notification_api_service)]
CurrentUser = Annotated[Principal, Depends(get_current_principal)]
IdempotencyHeader = Annotated[str | None, Header(alias="Idempotency-Key")]

_MAX_BIGINT = 2**63 - 1
_MAX_PAGE = 100_000


@router.get("", response_model=NotificationInboxResponse)
def get_inbox(
    principal: CurrentUser,
    service: NotificationApi,
    page: Annotated[int, Query(ge=1, le=_MAX_PAGE)] = 1,
    page_size: Annotated[int, Query(alias="pageSize", ge=1, le=50)] = 20,
) -> NotificationInboxResponse:
    """UC-14: list personal notifications newest-first with unread count."""
    return service.inbox(principal, page=page, page_size=page_size)


@router.post(
    "/{notificationId}/read",
    response_model=NotificationItemResponse,
    responses={404: {"model": ErrorResponse}},
)
def mark_notification_read(
    notification_id: Annotated[int, Path(alias="notificationId", gt=0, le=_MAX_BIGINT)],
    principal: CurrentUser,
    service: NotificationApi,
) -> NotificationItemResponse:
    """UC-14: mark one personal notification as read."""
    return service.mark_read(principal, notification_id)


@router.post("/read-all", response_model=MarkAllReadResponse)
def mark_all_notifications_read(
    principal: CurrentUser,
    service: NotificationApi,
) -> MarkAllReadResponse:
    """UC-14: mark all unread personal notifications as read."""
    return service.mark_all_read(principal)


@router.post(
    "/events/{eventId}/send",
    response_model=SendNoticeResponse,
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def send_event_notice(
    event_id: Annotated[int, Path(alias="eventId", gt=0, le=_MAX_BIGINT)],
    payload: CustomNoticeRequest,
    principal: CurrentUser,
    service: NotificationApi,
    idempotency_key: IdempotencyHeader = None,
) -> SendNoticeResponse:
    """UC-15: send Organizer custom notice (N8) to Registered participants."""
    return service.send_to_participants(
        principal,
        event_id,
        payload.subject,
        payload.body,
        idempotency_key=idempotency_key,
    )


@router.post(
    "/broadcast",
    response_model=SendNoticeResponse,
    responses={409: {"model": ErrorResponse}},
)
def broadcast_notice(
    payload: CustomNoticeRequest,
    principal: CurrentUser,
    service: NotificationApi,
    idempotency_key: IdempotencyHeader = None,
) -> SendNoticeResponse:
    """UC-16: send Admin system-wide broadcast (N9) to all Active accounts."""
    return service.broadcast(
        principal,
        payload.subject,
        payload.body,
        idempotency_key=idempotency_key,
    )


@router.put(
    "/organizers/{organizerId}/follow",
    response_model=FollowStatusResponse,
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def set_organizer_follow(
    organizer_id: Annotated[int, Path(alias="organizerId", gt=0, le=_MAX_BIGINT)],
    payload: FollowRequest,
    principal: CurrentUser,
    service: NotificationApi,
) -> FollowStatusResponse:
    """UC-23: Student with verified MSSV follows or unfollows an active Organizer."""
    return service.set_following(principal, organizer_id, following=payload.following)


@router.get("/following", response_model=FollowingListResponse)
def get_following(
    principal: CurrentUser,
    service: NotificationApi,
) -> FollowingListResponse:
    """UC-23: list Organizers currently followed by the signed-in Student."""
    return service.list_following(principal)


@router.get("/preferences", response_model=NotificationPreferencesResponse)
def get_notification_preferences(
    principal: CurrentUser,
    service: NotificationApi,
) -> NotificationPreferencesResponse:
    """F06-EXT (FR-44): read the signed-in account's email notification preference."""
    return service.get_preferences(principal)


@router.put("/preferences", response_model=NotificationPreferencesResponse)
def update_notification_preferences(
    payload: UpdateNotificationPreferencesRequest,
    principal: CurrentUser,
    service: NotificationApi,
) -> NotificationPreferencesResponse:
    """F06-EXT (FR-44): toggle the signed-in account's email notification preference."""
    return service.update_preferences(
        principal,
        email_notifications_enabled=payload.email_notifications_enabled,
    )
