"""F09-A inputs and views. The owner always comes from the authenticated principal."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    PositiveInt,
    StringConstraints,
    model_validator,
)
from pydantic.alias_generators import to_camel

from app.core.clock import APP_TIMEZONE
from app.models.todos import DESCRIPTION_MAX, TITLE_MAX

Semester = Literal["1", "2", "3"]  # 3 is the summer term.
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=TITLE_MAX)]
Description = Annotated[str, StringConstraints(max_length=DESCRIPTION_MAX)]
EventId = Annotated[int, Field(gt=0, le=2**63 - 1, strict=True)]


def _academic_year(value: str) -> str:
    start, _, end = value.partition("-")
    if not (len(start) == len(end) == 4 and start.isascii() and end.isascii()):
        raise ValueError("Use the form YYYY-YYYY.")
    if not (start.isdigit() and end.isdigit() and int(end) == int(start) + 1):
        raise ValueError("The two years must be consecutive, for example 2026-2027.")
    return value


AcademicYear = Annotated[str, AfterValidator(_academic_year)]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", alias_generator=to_camel, populate_by_name=True)


class TodoCreate(Model):
    academic_year: AcademicYear
    semester: Semester
    title: Title
    description: Description | None = None
    due_date: AwareDatetime | None = None
    related_event_id: EventId | None = None


class TodoUpdate(Model):
    """Absent fields stay as they are; null clears only description, dueDate, relatedEventId."""

    academic_year: AcademicYear | None = None
    semester: Semester | None = None
    title: Title | None = None
    description: Description | None = None
    due_date: AwareDatetime | None = None
    is_completed: Annotated[bool, Field(strict=True)] | None = None
    related_event_id: EventId | None = None

    @model_validator(mode="after")
    def _required_fields_not_null(self) -> "TodoUpdate":
        if not self.model_fields_set:
            raise ValueError("Send at least one field to change.")
        for name in ("academic_year", "semester", "title", "is_completed"):
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"{name} cannot be null.")
        return self


class TodoView(Model):
    id: PositiveInt
    academic_year: str
    semester: str
    title: str
    description: str | None
    due_date: AwareDatetime | None
    is_completed: bool
    related_event_id: PositiveInt | None
    created_at: AwareDatetime
    updated_at: AwareDatetime


class TodoList(Model):
    items: list[TodoView]


def local(value: datetime | None) -> datetime | None:
    return None if value is None else value.astimezone(APP_TIMEZONE)
