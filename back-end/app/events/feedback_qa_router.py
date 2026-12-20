"""FastAPI router for F12-A (Event Feedback) and F12-B (Event Q&A)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Path, status

from app.auth.dependencies import get_current_principal, get_identity_service
from app.auth.principal import Principal
from app.auth.service import IdentityService
from app.core.clock import Clock, get_clock
from app.core.database import get_store
from app.core.errors import ErrorResponse
from app.core.store import SQLAlchemyStore, Tx
from app.events.feedback_qa import FeedbackQaService, SqlAlchemyFeedbackQaRepository
from app.events.feedback_qa_schemas import (
    FeedbackCreate,
    FeedbackItem,
    FeedbackListResponse,
    InquiryAnswerRequest,
    InquiryCreate,
    InquiryItem,
    InquiryListResponse,
)
from app.notifications.email import EmailSender, get_email_sender
from app.notifications.service import build_notification_service

MAX_BIGINT = (1 << 63) - 1

router = APIRouter(
    prefix="/api",
    tags=["events-feedback-qa"],
    responses={code: {"model": ErrorResponse} for code in (401, 403, 404, 409, 422)},
)


class _IdentityAdapter:
    def __init__(self, identity: IdentityService) -> None:
        self._identity = identity

    def require_active(self, tx: Tx, principal: Principal) -> None:
        self._identity.get_account(tx, principal)

    def require_owner(self, tx: Tx, principal: Principal, owner_id: int) -> None:
        self._identity.require_owner(tx, principal, owner_id)


def get_feedback_qa_service(
    store: Annotated[SQLAlchemyStore, Depends(get_store)],
    identity: Annotated[IdentityService, Depends(get_identity_service)],
    clock: Annotated[Clock, Depends(get_clock)],
    email_sender: Annotated[EmailSender | None, Depends(get_email_sender)] = None,
) -> FeedbackQaService:
    return FeedbackQaService(
        store=store,
        repo=SqlAlchemyFeedbackQaRepository(),
        identity=_IdentityAdapter(identity),
        notifications=build_notification_service(email_sender=email_sender),
        clock=clock,
    )


# ---------------------------------------------------------------------------
# F12-A: Event Feedback (FR-64, FR-64.1)
# ---------------------------------------------------------------------------
@router.post(
    "/events/{event_id}/feedbacks",
    response_model=FeedbackItem,
    status_code=status.HTTP_201_CREATED,
)
def submit_event_feedback(
    event_id: Annotated[int, Path(ge=1, le=MAX_BIGINT)],
    payload: FeedbackCreate,
    service: Annotated[FeedbackQaService, Depends(get_feedback_qa_service)],
    principal: Annotated[Principal, Depends(get_current_principal)],
) -> FeedbackItem:
    return service.submit_feedback(principal=principal, event_id=event_id, payload=payload)


@router.get("/events/{event_id}/feedbacks", response_model=FeedbackListResponse)
def list_event_feedbacks(
    event_id: Annotated[int, Path(ge=1, le=MAX_BIGINT)],
    service: Annotated[FeedbackQaService, Depends(get_feedback_qa_service)],
) -> FeedbackListResponse:
    return service.list_feedbacks(event_id=event_id)


# ---------------------------------------------------------------------------
# F12-B: Event Q&A (FR-65, FR-65.1)
# ---------------------------------------------------------------------------
@router.post(
    "/events/{event_id}/inquiries",
    response_model=InquiryItem,
    status_code=status.HTTP_201_CREATED,
)
def create_event_inquiry(
    event_id: Annotated[int, Path(ge=1, le=MAX_BIGINT)],
    payload: InquiryCreate,
    service: Annotated[FeedbackQaService, Depends(get_feedback_qa_service)],
    principal: Annotated[Principal, Depends(get_current_principal)],
) -> InquiryItem:
    return service.create_inquiry(principal=principal, event_id=event_id, payload=payload)


@router.get("/events/{event_id}/inquiries", response_model=InquiryListResponse)
def list_event_inquiries(
    event_id: Annotated[int, Path(ge=1, le=MAX_BIGINT)],
    service: Annotated[FeedbackQaService, Depends(get_feedback_qa_service)],
) -> InquiryListResponse:
    return service.list_inquiries(event_id=event_id)


@router.patch("/inquiries/{inquiry_id}/answer", response_model=InquiryItem)
def answer_event_inquiry(
    inquiry_id: Annotated[int, Path(ge=1, le=MAX_BIGINT)],
    payload: InquiryAnswerRequest,
    service: Annotated[FeedbackQaService, Depends(get_feedback_qa_service)],
    principal: Annotated[Principal, Depends(get_current_principal)],
) -> InquiryItem:
    return service.answer_inquiry(principal=principal, inquiry_id=inquiry_id, payload=payload)
