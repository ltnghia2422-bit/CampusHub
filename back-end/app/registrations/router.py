"""Registration endpoints. Bind current principal and service when Auth and CMP-05 land."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path

from app.core.errors import ConflictError, ForbiddenError, NotFoundError
from app.registrations.schemas import CancellationRequest, ParticipationOutcome
from app.registrations.service import Principal, RegistrationError, RegistrationService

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
        reason = str(exc)
        if reason == "Inactive account":
            raise ForbiddenError(reason) from exc
        if reason in ("Participation unavailable", "Event unavailable"):
            raise NotFoundError(reason) from exc
        raise ConflictError(reason, code=reason.lower().replace(" ", "_")) from exc
