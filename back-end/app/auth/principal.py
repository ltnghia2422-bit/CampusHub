"""Immutable caller identity and account state (PA3 CMP-02, ADR-003)."""

from dataclasses import dataclass
from datetime import datetime

from app.models.identity import AccountStatus


@dataclass(frozen=True, slots=True)
class Principal:
    """Who is calling and until when. Holds no permission: those are read on every check."""

    user_id: int
    token_id: str
    expires_at: datetime


@dataclass(frozen=True, slots=True)
class AccountView:
    """The account as read inside one transaction; never carries the password hash."""

    status: AccountStatus
    mssv: str | None
    organizer_enabled: bool
    admin_enabled: bool
