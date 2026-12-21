"""FastAPI router for Events (F02, F03) and Tag Catalog (FR-52).

Boundary rule (AGENTS.md §5): this router only validates inputs, extracts
dependencies, and delegates to EventService / TagService. Domain errors
inherit AppError and are handled by register_error_handlers(application).
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.auth.adapters import CancellationIdentity, EventIdentity, EventPrincipal
from app.auth.dependencies import (
    get_event_identity,
    get_event_principal,
    get_identity_service,
    get_optional_event_principal,
)
from app.auth.service import IdentityService
from app.core.clock import Clock, get_clock
from app.core.database import get_store
from app.core.store import SQLAlchemyStore
from app.events.repository import (
    EventCancellationRepository,
    SqlAlchemyEventRepository,
    SqlAlchemyTagRepository,
)
from app.events.schemas import (
    EditOutcomeResponse,
    EventCancelRequest,
    EventCreate,
    EventDetailResponse,
    EventFilter,
    EventPageResponse,
    EventSortBy,
    EventStatus,
    EventSubmitRequest,
    EventUpdate,
    MyEventsResponse,
    ReviewAttemptResponse,
    TagCreate,
    TagDecisionRequest,
    TagRequestCreate,
    TagRequestResponse,
    TagRequestStatus,
    TagResponse,
    TagSortBy,
    TagUpdate,
)
from app.events.service import (
    CancellationDependencies,
    EventPrincipalProtocol,
    EventService,
)
from app.events.tags import TagService
from app.notifications.email import EmailSender, get_email_sender
from app.notifications.service import build_notification_service
from app.registrations.router import registration_service
from app.registrations.service import RegistrationService

router = APIRouter(prefix="/api", tags=["events"])


# ---------------------------------------------------------------------------
# Wired dependencies (core/, models/, auth/, notifications/, registrations/)
# ---------------------------------------------------------------------------
def get_event_session(
    store: Annotated[SQLAlchemyStore, Depends(get_store)],
) -> Iterator[Session]:
    """Yield a SQLAlchemy session from the configured store for event/tag reads & writes."""
    with store._session_factory() as session:
        yield session


def get_current_user(
    principal: Annotated[EventPrincipal, Depends(get_event_principal)],
) -> EventPrincipalProtocol:
    return principal


def get_optional_user(
    principal: Annotated[EventPrincipal | None, Depends(get_optional_event_principal)],
) -> EventPrincipalProtocol | None:
    return principal


def get_event_service(
    session: Annotated[Session, Depends(get_event_session)],
    store: Annotated[SQLAlchemyStore, Depends(get_store)],
    event_identity: Annotated[EventIdentity, Depends(get_event_identity)],
    identity_service: Annotated[IdentityService, Depends(get_identity_service)],
    reg_service: Annotated[RegistrationService, Depends(registration_service)],
    clock: Annotated[Clock, Depends(get_clock)],
    email_sender: Annotated[EmailSender | None, Depends(get_email_sender)] = None,
) -> EventService:
    notifications = build_notification_service(email_sender=email_sender)
    cancellation = CancellationDependencies(
        store=store,
        events=EventCancellationRepository(),
        registrations=reg_service,
        identity=CancellationIdentity(identity_service),
    )
    return EventService(
        repository=SqlAlchemyEventRepository(session),
        identity=event_identity,
        notifications=notifications,
        clock=clock,
        cancellation=cancellation,
    )


def get_tag_service(
    session: Annotated[Session, Depends(get_event_session)],
    event_identity: Annotated[EventIdentity, Depends(get_event_identity)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> TagService:
    return TagService(
        repository=SqlAlchemyTagRepository(session),
        identity=event_identity,
        clock=clock,
        notifications=None,
    )


# ---------------------------------------------------------------------------
# A. Public Discovery & Tags (F02)
# ---------------------------------------------------------------------------
@router.get("/events", response_model=EventPageResponse)
def list_public_events(
    service: Annotated[EventService, Depends(get_event_service)],
    page: Annotated[int, Query(ge=1)] = 1,
    q: Annotated[str | None, Query(max_length=200)] = None,
    start_date: date | None = None,
    end_date: date | None = None,
    organizer_id: Annotated[int | None, Query(gt=0)] = None,
    available: bool | None = None,
    tag_ids: Annotated[list[int] | None, Query()] = None,
    sort_by: EventSortBy = EventSortBy.STARTS_AT_ASC,
) -> EventPageResponse:
    try:
        filter_params = EventFilter(
            q=q,
            start_date=start_date,
            end_date=end_date,
            organizer_id=organizer_id,
            available=available,
            tag_ids=tag_ids or [],
            sort_by=sort_by,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc
    return service.discover(filter_params=filter_params, page=page)


@router.get("/events/{event_id}", response_model=EventDetailResponse)
def get_public_event_detail(
    event_id: int,
    service: Annotated[EventService, Depends(get_event_service)],
    principal: Annotated[EventPrincipalProtocol | None, Depends(get_optional_user)],
) -> EventDetailResponse:
    return service.details(principal=principal, event_id=event_id)


@router.get("/tags", response_model=list[TagResponse])
def list_approved_tags(
    service: Annotated[TagService, Depends(get_tag_service)],
    q: Annotated[str | None, Query(max_length=64)] = None,
    sort_by: TagSortBy = TagSortBy.NAME_ASC,
) -> list[TagResponse]:
    return service.list_approved_tags(q=q, sort_by=sort_by)


# ---------------------------------------------------------------------------
# B. Organizer Event Management (F03)
# ---------------------------------------------------------------------------
@router.get("/organizer/events", response_model=MyEventsResponse)
def list_my_events(
    service: Annotated[EventService, Depends(get_event_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
    event_status: Annotated[EventStatus | None, Query(alias="status")] = None,
) -> MyEventsResponse:
    return service.my_events(principal=principal, status=event_status)


@router.post(
    "/organizer/events",
    response_model=EventDetailResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_draft_event(
    payload: EventCreate,
    service: Annotated[EventService, Depends(get_event_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> EventDetailResponse:
    return service.create_draft(principal=principal, data=payload)


@router.get("/organizer/events/{event_id}", response_model=EventDetailResponse)
def get_owned_event(
    event_id: int,
    service: Annotated[EventService, Depends(get_event_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> EventDetailResponse:
    return service.owned_details(principal, event_id)


@router.put("/organizer/events/{event_id}", response_model=EditOutcomeResponse)
def update_event(
    event_id: int,
    payload: EventUpdate,
    service: Annotated[EventService, Depends(get_event_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> EditOutcomeResponse:
    return service.edit_event(principal=principal, event_id=event_id, data=payload)


@router.post(
    "/organizer/events/{event_id}/submit",
    response_model=ReviewAttemptResponse,
)
def submit_event_for_approval(
    event_id: int,
    payload: EventSubmitRequest,
    service: Annotated[EventService, Depends(get_event_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> ReviewAttemptResponse:
    return service.submit_event(
        principal=principal,
        event_id=event_id,
        expected_version=payload.expected_version,
    )


@router.post(
    "/organizer/events/{event_id}/cancel",
    response_model=EventDetailResponse,
)
def cancel_published_event(
    event_id: int,
    payload: EventCancelRequest,
    service: Annotated[EventService, Depends(get_event_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> EventDetailResponse:
    return service.cancel_event(
        principal=principal,
        event_id=event_id,
        reason=payload.reason,
    )


@router.delete(
    "/organizer/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_draft_event(
    event_id: int,
    service: Annotated[EventService, Depends(get_event_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> None:
    service.delete_draft(principal=principal, event_id=event_id)


# ---------------------------------------------------------------------------
# C. Tag Proposal & Admin Moderation (FR-52)
# ---------------------------------------------------------------------------
@router.post(
    "/organizer/tag-requests",
    response_model=TagRequestResponse,
    status_code=status.HTTP_201_CREATED,
)
def propose_tag(
    payload: TagRequestCreate,
    service: Annotated[TagService, Depends(get_tag_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> TagRequestResponse:
    return service.request_tag(principal=principal, payload=payload)


@router.get("/admin/tag-requests", response_model=list[TagRequestResponse])
def list_tag_requests(
    service: Annotated[TagService, Depends(get_tag_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
    request_status: Annotated[TagRequestStatus | None, Query(alias="status")] = None,
) -> list[TagRequestResponse]:
    return service.list_tag_requests(principal=principal, status=request_status)


@router.post(
    "/admin/tags",
    response_model=TagResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_tag(
    payload: TagCreate,
    service: Annotated[TagService, Depends(get_tag_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> TagResponse:
    return service.create_tag(principal=principal, payload=payload)


@router.put("/admin/tags/{tag_id}", response_model=TagResponse)
def update_tag(
    tag_id: int,
    payload: TagUpdate,
    service: Annotated[TagService, Depends(get_tag_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> TagResponse:
    return service.update_tag(principal=principal, tag_id=tag_id, payload=payload)


@router.delete("/admin/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(
    tag_id: int,
    service: Annotated[TagService, Depends(get_tag_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> None:
    service.delete_tag(principal=principal, tag_id=tag_id)


@router.post(
    "/admin/tag-requests/{request_id}/decision",
    response_model=TagRequestResponse,
)
def decide_tag_request(
    request_id: int,
    payload: TagDecisionRequest,
    service: Annotated[TagService, Depends(get_tag_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> TagRequestResponse:
    return service.decide_tag(
        principal=principal,
        request_id=request_id,
        payload=payload,
    )
