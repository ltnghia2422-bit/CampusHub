"""CMP-07: SQLAlchemy table mappings. Importing this package registers every table."""

from app.models.base import Base
from app.models.events import (
    Event,
    EventReview,
    EventStatus,
    EventTag,
    ReviewKind,
    ReviewStatus,
    ReviewTag,
    Tag,
    TagRequest,
)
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
    "Event",
    "EventReview",
    "EventStatus",
    "EventTag",
    "ReviewKind",
    "ReviewStatus",
    "ReviewTag",
    "Tag",
    "TagRequest",
    "AccountStatus",
    "Base",
    "EligibleStudent",
    "IdentityAction",
    "OrganizerRequest",
    "RequestStatus",
    "TokenRevocation",
    "User",
]
