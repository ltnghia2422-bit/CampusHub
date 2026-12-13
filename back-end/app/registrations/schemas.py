"""UC-10. Caller identity and timestamps never come from request data."""

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, PositiveInt
from pydantic.alias_generators import to_camel

from app.models.participation import ParticipationStatus


class RegistrationRequest(BaseModel):
    """Validated route parameters. No body is required."""

    model_config = ConfigDict(extra="forbid", alias_generator=to_camel, populate_by_name=True)
    event_id: PositiveInt = Field(strict=True)


class ParticipationOutcome(BaseModel):
    model_config = ConfigDict(extra="forbid", alias_generator=to_camel, populate_by_name=True)
    event_id: PositiveInt
    cycle_no: PositiveInt
    status: ParticipationStatus
    requested_at: AwareDatetime
    changed_at: AwareDatetime
    remaining_seats: int = Field(ge=0)


class CancellationRequest(BaseModel):
    """The account always comes from the authenticated principal."""

    model_config = ConfigDict(extra="forbid")
    expected_cycle: PositiveInt = Field(alias="expectedCycle", strict=True)


class ReadModel(BaseModel):
    model_config = ConfigDict(extra="forbid", alias_generator=to_camel, populate_by_name=True)


class RosterItem(ReadModel):
    full_name: str
    mssv: str | None
    email: str
    requested_at: AwareDatetime
    changed_at: AwareDatetime
    status: ParticipationStatus


class RosterSummary(ReadModel):
    capacity: PositiveInt
    registered: int
    pending: int
    cancelled_by_user: int
    cancelled_by_organizer: int
    rejected_full: int


class RosterView(ReadModel):
    items: list[RosterItem]
    page: PositiveInt
    page_size: PositiveInt
    total: int
    summary: RosterSummary
