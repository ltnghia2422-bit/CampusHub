"""Registration endpoints with Bearer authentication and transactional account checks."""

from collections.abc import Callable, Mapping
from secrets import compare_digest
from typing import Annotated, Any, cast

from fastapi import APIRouter, Body, Depends, Header, HTTPException, Path, Query, Request
from pydantic import SecretStr
from pydantic_settings import BaseSettings

from app.auth.adapters import RegistrationsIdentity
from app.auth.dependencies import get_current_principal, get_identity_service
from app.auth.service import IdentityService
from app.core.clock import Clock, get_clock
from app.core.database import get_store
from app.core.errors import AppError, ConflictError, ErrorResponse, ForbiddenError, NotFoundError
from app.core.store import SQLAlchemyStore
from app.core.tokens import TokenService, get_token_service
from app.models.participation import ParticipationStatus
from app.notifications.email import EmailSender, get_email_sender
from app.notifications.service import build_notification_service
from app.registrations.repository import RegistrationRepository
from app.registrations.schemas import (
    CancellationRequest,
    MyRegistrations,
    ParticipationOutcome,
    RosterView,
)
from app.registrations.service import (
    Notifications,
    Principal,
    PriorityReleaseTask,
    RegistrationError,
    RegistrationService,
)

router = APIRouter(
    prefix="/api/registrations",
    tags=["registrations"],
    responses={code: {"model": ErrorResponse} for code in (401, 403, 422)},
)
write_errors: dict[int | str, dict[str, object]] = {
    code: {"model": ErrorResponse} for code in (404, 409, 503)
}


current_principal = get_current_principal


def get_registration_notifications(
    email_sender: Annotated[EmailSender | None, Depends(get_email_sender)] = None,
) -> Notifications | None:
    """Bind the transactional notification provider (#22, #99, #108, #192)."""
    return build_notification_service(email_sender=email_sender)


_DEFAULT_REGISTRATION_NOTIFICATIONS = get_registration_notifications


def registration_service(
    store: Annotated[SQLAlchemyStore, Depends(get_store)],
    identity: Annotated[IdentityService, Depends(get_identity_service)],
    clock: Annotated[Clock, Depends(get_clock)],
    notifications: Annotated[Notifications | None, Depends(get_registration_notifications)],
) -> RegistrationService:
    return RegistrationService(
        store=store,
        repo=RegistrationRepository(),
        identity=RegistrationsIdentity(identity),
        notifications=notifications,
        release=None,
        clock=clock,
    )


def build_release_task(
    dependency_overrides: Mapping[Callable[..., Any], Callable[..., Any]] | None = None,
) -> PriorityReleaseTask | None:
    """Use the HTTP service wiring at startup, without opening a request session."""
    overrides = dependency_overrides or {}
    if get_registration_notifications in overrides:
        notifications = cast(Notifications | None, overrides[get_registration_notifications]())
    elif get_registration_notifications is not _DEFAULT_REGISTRATION_NOTIFICATIONS:
        notifications = get_registration_notifications()
    else:
        email_sender = (
            cast(EmailSender, overrides[get_email_sender]())
            if get_email_sender in overrides
            else get_email_sender()
        )
        notifications = get_registration_notifications(email_sender=email_sender)
    if notifications is None:
        return None
    store = cast(SQLAlchemyStore, overrides.get(get_store, get_store)())
    clock = cast(Clock, overrides.get(get_clock, get_clock)())
    if get_identity_service in overrides:
        identity = cast(IdentityService, overrides[get_identity_service]())
    else:
        tokens = (
            cast(TokenService, overrides[get_token_service]())
            if get_token_service in overrides
            else get_token_service(clock)
        )
        identity = get_identity_service(store, tokens, clock)
    return PriorityReleaseTask(registration_service(store, identity, clock, notifications))


@router.post("/events/{eventId}/cancel", response_model_by_alias=True, responses=write_errors)
def cancel_participation(
    event_id: Annotated[int, Path(alias="eventId", gt=0)],
    payload: CancellationRequest,
    principal: Annotated[Principal, Depends(current_principal)],
    service: Annotated[RegistrationService, Depends(registration_service)],
) -> ParticipationOutcome:
    try:
        return service.cancel_participation(principal, event_id, payload.expected_cycle)
    except RegistrationError as exc:
        raise _registration_error(exc) from exc


def _registration_error(exc: RegistrationError) -> AppError:
    reason = str(exc)
    if reason == "Inactive account":
        return ForbiddenError(reason)
    if reason in ("Participation unavailable", "Event unavailable"):
        return NotFoundError(reason)
    return ConflictError(reason, code=reason.lower().replace(" ", "_"))


@router.post(
    "/events/{eventId}",
    response_model_by_alias=True,
    responses=write_errors,
)
def request_participation(
    event_id: Annotated[int, Path(alias="eventId", gt=0, le=2**63 - 1)],
    principal: Annotated[Principal, Depends(current_principal)],
    service: Annotated[RegistrationService, Depends(registration_service)],
    payload: Annotated[dict[str, object] | None, Body(max_length=0)] = None,
) -> ParticipationOutcome:
    """Request a seat for the current account. Omit the body or send an empty object."""
    try:
        return service.request_participation(principal, event_id)
    except RegistrationError as exc:
        raise _registration_error(exc) from exc


class SchedulerSettings(BaseSettings):
    scheduler_secret: SecretStr | None = None


internal_router = APIRouter(prefix="/api/internal/registrations", tags=["internal"])


@internal_router.post("/release")
def trigger_release(
    request: Request, supplied: Annotated[str | None, Header(alias="X-Scheduler-Secret")] = None
) -> dict[str, int]:
    expected = SchedulerSettings().scheduler_secret
    if expected is None or not expected.get_secret_value().strip():
        raise HTTPException(status_code=503, detail="Scheduler unavailable")
    if not supplied or not compare_digest(supplied.encode(), expected.get_secret_value().encode()):
        raise HTTPException(status_code=403, detail="Forbidden")
    task: PriorityReleaseTask | None = request.app.state.release_task
    if task is None:
        raise HTTPException(status_code=503, detail="Release integration unavailable")
    return {"processed": task.tick()}


@router.get("/events/{eventId}/registrants", responses={404: {"model": ErrorResponse}})
def registrants(
    event_id: Annotated[int, Path(alias="eventId", gt=0)],
    principal: Annotated[Principal, Depends(current_principal)],
    service: Annotated[RegistrationService, Depends(registration_service)],
    q: str = "",
    status: ParticipationStatus | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
) -> RosterView:
    return service.registrants(principal, event_id, q=q, status=status, page=page)


@router.get("/me")
def my_registrations(
    principal: Annotated[Principal, Depends(current_principal)],
    service: Annotated[RegistrationService, Depends(registration_service)],
    page: Annotated[int, Query(ge=1)] = 1,
) -> MyRegistrations:
    return service.my_registrations(principal, page=page)
