"""HTTP interface (CMP-01) for F07 admin event reviews."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query

from app.auth.dependencies import get_current_principal, get_identity_service
from app.auth.principal import Principal
from app.auth.service import IdentityService
from app.core.clock import Clock, get_clock
from app.core.database import get_store
from app.core.errors import ErrorResponse
from app.core.store import SQLAlchemyStore
from app.events.review_schemas import (
    ReviewDecisionRequest,
    ReviewDecisionResponse,
    ReviewDetailResponse,
    ReviewQueueResponse,
)
from app.events.reviews import EventReviewRepository, EventReviewService
from app.models.events import ReviewKind, ReviewStatus
from app.notifications.email import EmailSender, get_email_sender
from app.notifications.service import build_notification_service

MAX_BIGINT = 2**63 - 1

router = APIRouter(
    prefix="/api/admin/reviews",
    tags=["admin-reviews"],
    responses={code: {"model": ErrorResponse} for code in (401, 403, 422)},
)


def get_review_service(
    store: Annotated[SQLAlchemyStore, Depends(get_store)],
    identity: Annotated[IdentityService, Depends(get_identity_service)],
    clock: Annotated[Clock, Depends(get_clock)],
    email_sender: Annotated[EmailSender, Depends(get_email_sender)],
) -> EventReviewService:
    return EventReviewService(
        store=store,
        repo=EventReviewRepository(),
        identity=identity,
        notifications=build_notification_service(email_sender=email_sender),
        clock=clock,
    )


ReviewApi = Annotated[EventReviewService, Depends(get_review_service)]
CurrentUser = Annotated[Principal, Depends(get_current_principal)]


@router.get("", response_model=ReviewQueueResponse)
def list_review_queue(
    principal: CurrentUser,
    service: ReviewApi,
    review_status: Annotated[ReviewStatus | None, Query(alias="status")] = None,
    kind: ReviewKind | None = None,
    include_invalidated: Annotated[bool, Query(alias="includeInvalidated")] = False,
    include_decided: Annotated[bool, Query(alias="includeDecided")] = False,
    page: Annotated[int, Query(ge=1, le=100_000)] = 1,
    page_size: Annotated[int, Query(alias="pageSize", ge=1, le=50)] = 10,
) -> ReviewQueueResponse:
    """UC-18 / FR-45: Admin event review queue (defaults to open PendingReview/InReview)."""
    return service.review_queue(
        principal,
        status=review_status,
        kind=kind,
        include_invalidated=include_invalidated,
        include_decided=include_decided,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{reviewId}",
    response_model=ReviewDetailResponse,
    responses={404: {"model": ErrorResponse}},
)
def get_review_detail(
    review_id: Annotated[int, Path(alias="reviewId", gt=0, le=MAX_BIGINT)],
    principal: CurrentUser,
    service: ReviewApi,
    mark_in_review: Annotated[bool, Query(alias="markInReview")] = False,
) -> ReviewDetailResponse:
    """UC-18 / FR-46: Admin event review details with optional non-exclusive InReview mark."""
    return service.review_details(principal, review_id, mark_in_review=mark_in_review)


@router.post(
    "/{reviewId}/decision",
    response_model=ReviewDecisionResponse,
    responses={404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}},
)
def decide_review(
    review_id: Annotated[int, Path(alias="reviewId", gt=0, le=MAX_BIGINT)],
    payload: ReviewDecisionRequest,
    principal: CurrentUser,
    service: ReviewApi,
) -> ReviewDecisionResponse:
    """UC-18 / FR-47..49: Atomically approve or reject a pending event review."""
    return service.decide_review(
        principal,
        review_id,
        expected_version=payload.expected_version,
        approve=payload.approve,
        note=payload.note,
    )
