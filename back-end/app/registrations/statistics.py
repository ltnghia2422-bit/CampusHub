from typing import Annotated

from fastapi import APIRouter, Depends, Path
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from app.core.errors import ForbiddenError, NotFoundError
from app.core.store import Tx, transaction
from app.models.identity import AccountStatus
from app.models.participation import ParticipationStatus as State
from app.registrations.router import current_principal, registration_service
from app.registrations.service import Principal, RegistrationService

router = APIRouter(prefix="/api", tags=["organizer statistics"])
Actor = Annotated[Principal, Depends(current_principal)]
Service = Annotated[RegistrationService, Depends(registration_service)]


class Counts(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
    capacity: int
    registered: int
    pending: int
    cancelled: int
    rejected_full: int
    remaining: int
    attended_count: int | None
    attendance_rate: float | None


class EventStats(Counts):
    event_id: int
    title: str


class Dashboard(Counts):
    events: dict[str, int]
    total_registrations: int


def counts(capacity: int, data: dict[str, int], present: int | None) -> Counts:
    registered = data.get(State.REGISTERED, 0)
    return Counts(
        capacity=capacity,
        registered=registered,
        pending=data.get(State.PENDING_CONFIRMATION, 0),
        cancelled=data.get(State.CANCELLED_BY_USER, 0) + data.get(State.CANCELLED_BY_ORGANIZER, 0),
        rejected_full=data.get(State.REJECTED_FULL, 0),
        remaining=capacity - registered,
        attended_count=present,
        attendance_rate=round(present * 100 / registered, 2) if present and registered else None,
    )


def organizer(service: RegistrationService, tx: Tx, principal: Principal) -> None:
    account = service.identity.current_account(tx, principal)
    if account.status != AccountStatus.ACTIVE or not account.organizer_enabled:
        raise ForbiddenError("Organizer required")


@router.get("/events/{event_id}/stats")
def event_stats(
    event_id: Annotated[int, Path(gt=0, le=2**63 - 1)], principal: Actor, service: Service
) -> EventStats:
    with transaction(service.store) as tx:
        organizer(service, tx, principal)
        event = service.repo.roster_event(tx, event_id)
        if event is None:
            raise NotFoundError("Event unavailable")
        if event.owner_id != principal.user_id:
            raise ForbiddenError("Event owner required")
        _, capacity, states, present = service.repo.organizer_totals(
            tx, principal.user_id, event_id
        )
        summary = counts(capacity, states, present)
        return EventStats(event_id=event_id, title=event.title, **summary.model_dump())


@router.get("/organizers/me/stats")
def dashboard(principal: Actor, service: Service) -> Dashboard:
    with transaction(service.store) as tx:
        organizer(service, tx, principal)
        events, capacity, states, present = service.repo.organizer_totals(tx, principal.user_id)
        summary = counts(capacity, states, present)
        return Dashboard(
            events=events, total_registrations=sum(states.values()), **summary.model_dump()
        )
