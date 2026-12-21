"""Pydantic request/response schemas for auth (JSON is camelCase; unknown fields are rejected)."""

import re
from datetime import datetime
from enum import StrEnum
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictStr,
    model_validator,
)
from pydantic.alias_generators import to_camel

from app.core.clock import APP_TIMEZONE
from app.core.passwords import password_profile_errors
from app.models.identity import AccountStatus, OrganizerRequest, RequestStatus, User

_EMAIL = re.compile(r"[^@\s]+@[^@\s.]+(\.[^@\s.]+)+")


def _normalized_email(value: str) -> str:
    email = value.strip().lower()
    if not _EMAIL.fullmatch(email):
        raise ValueError("Enter a valid email address.")
    return email


def _nonblank_name(value: str) -> str:
    name = value.strip()
    if not name:
        raise ValueError("Full name must not be blank.")
    return name


def _nonblank_note(value: str) -> str:
    note = value.strip()
    if not note:
        raise ValueError("A note is required.")
    return note


def _lookup_email(value: str) -> str:
    # Sign-in does not judge the syntax: an unknown or odd address is a 401, not a 422.
    email = value.strip().lower()
    if not email:
        raise ValueError("Email must not be blank.")
    return email


def _nonblank_password(value: str) -> str:
    # Only presence is checked: a password outside BR-18 is simply wrong (401), not invalid.
    if not value:
        raise ValueError("Password must not be empty.")
    return value


def _acceptable_password(value: str) -> str:
    # The message names the rule, never the value (it may be a real password).
    errors = password_profile_errors(value)
    if errors:
        raise ValueError(" ".join(errors))
    return value


class Schema(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel, populate_by_name=True, extra="forbid", from_attributes=True
    )


class RegisterRequest(Schema):
    email: Annotated[StrictStr, AfterValidator(_normalized_email)]
    full_name: Annotated[StrictStr, Field(max_length=120), AfterValidator(_nonblank_name)]
    password: Annotated[StrictStr, AfterValidator(_acceptable_password)]


class Me(Schema):
    id: int
    email: str
    full_name: str
    status: AccountStatus
    mssv: str | None
    is_student: bool
    can_organize: bool
    can_administer: bool

    @classmethod
    def of(cls, user: User) -> "Me":
        active = user.status == AccountStatus.ACTIVE
        return cls(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            status=AccountStatus(user.status),
            mssv=user.mssv,
            is_student=user.mssv is not None,
            can_organize=active and user.organizer_enabled,
            can_administer=active and user.admin_enabled,
        )


class LoginRequest(Schema):
    email: Annotated[StrictStr, AfterValidator(_lookup_email)]
    password: Annotated[StrictStr, AfterValidator(_nonblank_password)]


class LoginResponse(Schema):
    access_token: str
    token_type: str
    expires_at: datetime
    user: Me


class ChangeAccountRequest(Schema):
    """What an Admin changes on one account. An absent field is left alone; `mssv: null`
    revokes the MSSV; `null` for any other field is an error."""

    mssv: StrictStr | None = None
    is_organizer: StrictBool | None = None
    is_admin: StrictBool | None = None
    status: AccountStatus | None = None
    note: Annotated[StrictStr, AfterValidator(_nonblank_note)]

    @model_validator(mode="after")
    def _check_fields(self) -> "ChangeAccountRequest":
        given = self.model_fields_set
        for name in ("is_organizer", "is_admin", "status"):
            if name in given and getattr(self, name) is None:
                raise ValueError(f"{name} must not be null.")
        if "mssv" in given and self.mssv is not None:
            self.mssv = self.mssv.strip()
            if not self.mssv:
                raise ValueError("MSSV must not be blank; send null to revoke it.")
        if not given & {"mssv", "is_organizer", "is_admin", "status"}:
            raise ValueError("Nothing to change.")
        return self


def _optional_note(value: str | None) -> str | None:
    if value is None:
        return None
    note = value.strip()
    if not note:
        raise ValueError("A note, if given, must not be blank.")
    return note


class OrganizerRequestCreate(Schema):
    note: Annotated[StrictStr | None, AfterValidator(_optional_note)] = None


class DecisionRequest(Schema):
    approve: StrictBool
    note: Annotated[StrictStr, AfterValidator(_nonblank_note)]


class OrganizerRequestView(Schema):
    id: int
    status: RequestStatus
    note: str | None
    submitted_at: datetime
    decision_note: str | None
    decided_at: datetime | None

    @classmethod
    def of(cls, row: OrganizerRequest) -> "OrganizerRequestView":
        return cls(
            id=row.id,
            status=RequestStatus(row.status),
            note=row.request_note,
            submitted_at=row.submitted_at.astimezone(APP_TIMEZONE),
            decision_note=row.decision_note,
            decided_at=None if row.decided_at is None else row.decided_at.astimezone(APP_TIMEZONE),
        )


class DecidedBy(Schema):
    id: int
    full_name: str


class OrganizerRequestAdminView(OrganizerRequestView):
    applicant: Me
    decided_by: DecidedBy | None


class Capability(StrEnum):
    STUDENT = "student"
    ORGANIZER = "organizer"
    ADMIN = "admin"


class Page[T](Schema):
    items: list[T]
    page: int
    page_size: int
    total: int


class EligibleStudentView(Schema):
    mssv: str
    school_email: str

    @classmethod
    def of(cls, mssv: str) -> "EligibleStudentView":
        # Derived, not stored (PA2 D01, BR-01; PA3 §5.2.1).
        return cls(mssv=mssv, school_email=f"{mssv}@hcmus.edu.vn")
