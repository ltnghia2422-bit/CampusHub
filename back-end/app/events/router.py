"""FastAPI router for Events (F02, F03) and Tag Catalog (FR-52).

Boundary rule (AGENTS.md §5): this router only validates inputs, extracts
dependencies, delegates to EventService / TagService, and maps domain errors
to HTTPException.
"""

from __future__ import annotations

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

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
from app.events.service import EventError, EventPrincipalProtocol, EventService
from app.events.tags import TagError, TagService

router = APIRouter(prefix="/api", tags=["events"])


# ---------------------------------------------------------------------------
# Dependency placeholders — to be wired once core/, models/, auth/, and
# notifications/ are merged (tracked in Plan_v2.md).
# ---------------------------------------------------------------------------
def get_event_service() -> EventService:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail=(
            "EventService dependency is not wired yet "
            "(waiting for core/models/auth/notifications)."
        ),
    )


def get_tag_service() -> TagService:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="TagService dependency is not wired yet (waiting for core/models/auth).",
    )


def get_current_user() -> EventPrincipalProtocol:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Authentication dependency is not wired yet (waiting for auth module).",
    )


def get_optional_user() -> EventPrincipalProtocol | None:
    return None


def _raise_http(exc: EventError | TagError) -> HTTPException:
    return HTTPException(
        status_code=exc.status_code,
        detail={"error": {"code": exc.code, "message": exc.message}},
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
        return service.discover(filter_params=filter_params, page=page)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc
    except EventError as exc:
        raise _raise_http(exc) from exc


@router.get("/events/{event_id}", response_model=EventDetailResponse)
def get_public_event_detail(
    event_id: int,
    service: Annotated[EventService, Depends(get_event_service)],
    principal: Annotated[EventPrincipalProtocol | None, Depends(get_optional_user)],
) -> EventDetailResponse:
    try:
        return service.details(principal=principal, event_id=event_id)
    except EventError as exc:
        raise _raise_http(exc) from exc


@router.get("/tags", response_model=list[TagResponse])
def list_approved_tags(
    service: Annotated[TagService, Depends(get_tag_service)],
    q: Annotated[str | None, Query(max_length=64)] = None,
    sort_by: TagSortBy = TagSortBy.NAME_ASC,
) -> list[TagResponse]:
    try:
        return service.list_approved_tags(q=q, sort_by=sort_by)
    except TagError as exc:
        raise _raise_http(exc) from exc


# ---------------------------------------------------------------------------
# B. Organizer Event Management (F03)
# ---------------------------------------------------------------------------
@router.get("/organizer/events", response_model=MyEventsResponse)
def list_my_events(
    service: Annotated[EventService, Depends(get_event_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
    event_status: Annotated[EventStatus | None, Query(alias="status")] = None,
) -> MyEventsResponse:
    try:
        return service.my_events(principal=principal, status=event_status)
    except EventError as exc:
        raise _raise_http(exc) from exc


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
    try:
        return service.create_draft(principal=principal, data=payload)
    except EventError as exc:
        raise _raise_http(exc) from exc


@router.put("/organizer/events/{event_id}", response_model=EditOutcomeResponse)
def update_event(
    event_id: int,
    payload: EventUpdate,
    service: Annotated[EventService, Depends(get_event_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> EditOutcomeResponse:
    try:
        return service.edit_event(principal=principal, event_id=event_id, data=payload)
    except EventError as exc:
        raise _raise_http(exc) from exc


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
    try:
        return service.submit_event(
            principal=principal,
            event_id=event_id,
            expected_version=payload.expected_version,
        )
    except EventError as exc:
        raise _raise_http(exc) from exc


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
    try:
        return service.cancel_event(
            principal=principal,
            event_id=event_id,
            reason=payload.reason,
        )
    except EventError as exc:
        raise _raise_http(exc) from exc


@router.delete(
    "/organizer/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_draft_event(
    event_id: int,
    service: Annotated[EventService, Depends(get_event_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> None:
    try:
        service.delete_draft(principal=principal, event_id=event_id)
    except EventError as exc:
        raise _raise_http(exc) from exc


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
    try:
        return service.request_tag(principal=principal, payload=payload)
    except TagError as exc:
        raise _raise_http(exc) from exc


@router.get("/admin/tag-requests", response_model=list[TagRequestResponse])
def list_tag_requests(
    service: Annotated[TagService, Depends(get_tag_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
    request_status: Annotated[TagRequestStatus | None, Query(alias="status")] = None,
) -> list[TagRequestResponse]:
    try:
        return service.list_tag_requests(principal=principal, status=request_status)
    except TagError as exc:
        raise _raise_http(exc) from exc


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
    try:
        return service.create_tag(principal=principal, payload=payload)
    except TagError as exc:
        raise _raise_http(exc) from exc


@router.put("/admin/tags/{tag_id}", response_model=TagResponse)
def update_tag(
    tag_id: int,
    payload: TagUpdate,
    service: Annotated[TagService, Depends(get_tag_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> TagResponse:
    try:
        return service.update_tag(principal=principal, tag_id=tag_id, payload=payload)
    except TagError as exc:
        raise _raise_http(exc) from exc


@router.delete("/admin/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(
    tag_id: int,
    service: Annotated[TagService, Depends(get_tag_service)],
    principal: Annotated[EventPrincipalProtocol, Depends(get_current_user)],
) -> None:
    try:
        service.delete_tag(principal=principal, tag_id=tag_id)
    except TagError as exc:
        raise _raise_http(exc) from exc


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
    try:
        return service.decide_tag(
            principal=principal,
            request_id=request_id,
            payload=payload,
        )
    except TagError as exc:
        raise _raise_http(exc) from exc
