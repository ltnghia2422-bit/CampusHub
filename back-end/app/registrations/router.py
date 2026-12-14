"""Registration endpoints. Bind current principal and service when Auth and CMP-05 land."""

from secrets import compare_digest
from typing import Annotated

from fastapi import APIRouter, Body, Depends, Header, HTTPException, Path, Query, Request
from pydantic import SecretStr
from pydantic_settings import BaseSettings

from app.core.errors import AppError, ConflictError, ErrorResponse, ForbiddenError, NotFoundError
from app.models.participation import ParticipationStatus
from app.registrations.schemas import (
    CancellationRequest,
    MyRegistrations,
    ParticipationOutcome,
    RosterView,
)
from app.registrations.service import (
    Principal,
    PriorityReleaseTask,
    RegistrationError,
    RegistrationService,
)

router = APIRouter(prefix="/api/registrations", tags=["registrations"])


def current_principal() -> Principal:
    raise HTTPException(status_code=503, detail="Identity integration unavailable")


def registration_service() -> RegistrationService:
    raise HTTPException(status_code=503, detail="Registration integration unavailable")


@router.post("/events/{eventId}/cancel", response_model_by_alias=True)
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
    responses={code: {"model": ErrorResponse} for code in (401, 403, 404, 409, 422, 503)},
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


@router.get("/events/{eventId}/registrants")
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
