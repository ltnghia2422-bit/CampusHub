"""Pydantic request/response schemas for auth (JSON is camelCase; unknown fields are rejected)."""

import re
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, StrictStr
from pydantic.alias_generators import to_camel

from app.core.passwords import password_profile_errors
from app.models.identity import AccountStatus, User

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
    full_name: Annotated[StrictStr, AfterValidator(_nonblank_name)]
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
