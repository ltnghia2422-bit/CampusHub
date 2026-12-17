"""Owner-only attendance and roster filters (FR-56, BR-19)."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator
from pydantic.alias_generators import to_camel

from app.core.clock import APP_TIMEZONE
from app.core.errors import ConflictError, ForbiddenError, NotFoundError
from app.core.store import Tx, transaction
from app.models.events import Event, EventStatus
from app.models.identity import AccountStatus
from app.models.participation import ParticipationStatus as State
from app.registrations.router import current_principal, registration_service
from app.registrations.service import Principal, RegistrationService

router = APIRouter(prefix="/api/events", tags=["attendance"])
Id = Annotated[int, Path(gt=0, le=2**63 - 1)]
Actor = Annotated[Principal, Depends(current_principal)]
Service = Annotated[RegistrationService, Depends(registration_service)]


class AttendanceChange(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    attended: StrictBool
    expected_cycle: int | None = Field(default=None, alias="expectedCycle", gt=0)


class Result(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
    user_id: int
    cycle_no: int
    attended_at: datetime | None

    @field_validator("attended_at")
    @classmethod
    def local_time(cls, value: datetime | None) -> datetime | None:
        return value.astimezone(APP_TIMEZONE) if value is not None else None


class Entry(Result):
    full_name: str
    mssv: str | None
    status: State


class AttendancePage(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
    title: str
    items: list[Entry]
    registered: int
    attended_count: int
    attendance_rate: float | None
    total: int
    page: int
    page_size: int


def owner(service: RegistrationService, tx: Tx, principal: Principal, event: Event | None) -> Event:
    account = service.identity.current_account(tx, principal)
    if account.status != AccountStatus.ACTIVE or not account.organizer_enabled:
        raise ForbiddenError("Organizer required")
    if event is None:
        raise NotFoundError("Event unavailable")
    if event.owner_id != principal.user_id:
        raise ForbiddenError("Event owner required")
    return event


@router.get("/{event_id}/attendance")
def attendance(
    event_id: Id,
    principal: Actor,
    service: Service,
    page: Annotated[int, Query(ge=1, le=1000000)] = 1,
    attended: bool | None = None,
    q: Annotated[str, Query(max_length=200)] = "",
) -> AttendancePage:
    with transaction(service.store) as tx:
        event = owner(service, tx, principal, service.repo.roster_event(tx, event_id))
        size = 10
        registered, count = service.repo.attendance_totals(tx, event_id)
        total, rows = service.repo.roster_page(
            tx, event_id, q.strip(), None, (page - 1) * size, size, attended=attended
        )
        return AttendancePage(
            title=event.title,
            items=[
                Entry(
                    user_id=p.user_id,
                    cycle_no=p.cycle_no,
                    full_name=u.full_name,
                    mssv=u.mssv,
                    status=State(p.status),
                    attended_at=p.attended_at,
                )
                for p, u in rows
            ],
            registered=registered,
            attended_count=count,
            attendance_rate=round(count * 100 / registered, 2) if registered and count else None,
            total=total,
            page=page,
            page_size=size,
        )


@router.patch("/{event_id}/participants/{user_id}/attendance")
def mark(
    event_id: Id, user_id: Id, payload: AttendanceChange, principal: Actor, service: Service
) -> Result:
    with transaction(service.store) as tx:
        event = owner(service, tx, principal, service.repo.lock_event(tx, event_id))
        pair = service.repo.current(tx, event_id, user_id)
        if pair is None:
            raise NotFoundError("Participation unavailable")
        if event.status != EventStatus.PUBLISHED or pair.status != State.REGISTERED:
            raise ConflictError("Only confirmed registrations can be marked")
        if payload.expected_cycle is not None and payload.expected_cycle != pair.cycle_no:
            raise ConflictError("Stale cycle", code="stale_cycle")
        if payload.attended != (pair.attended_at is not None):
            pair.attended_at = service.clock.now() if payload.attended else None
            pair.attended_by = principal.user_id if payload.attended else None
        return Result(user_id=user_id, cycle_no=pair.cycle_no, attended_at=pair.attended_at)
