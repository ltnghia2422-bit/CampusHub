"""CMP-07: SQLAlchemy table mappings. Importing this package registers every table."""

from app.models.base import Base
from app.models.identity import (
    AccountStatus,
    EligibleStudent,
    IdentityAction,
    OrganizerRequest,
    RequestStatus,
    TokenRevocation,
    User,
)

__all__ = [
    "AccountStatus",
    "Base",
    "EligibleStudent",
    "IdentityAction",
    "OrganizerRequest",
    "RequestStatus",
    "TokenRevocation",
    "User",
]
