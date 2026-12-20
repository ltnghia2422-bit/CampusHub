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
from app.models.feedback_qa import EventFeedback, EventInquiry
from app.models.identity import (
    AccountStatus,
    EligibleStudent,
    IdentityAction,
    OrganizerRequest,
    RequestStatus,
    TokenRevocation,
    User,
)
from app.models.participation import (
    Follow,
    NoticeKind,
    Notification,
    NotificationMessage,
    Participation,
    ParticipationChange,
    ParticipationStatus,
)
from app.models.todos import StudentTodo

__all__ = [
    "Follow",
    "NoticeKind",
    "Notification",
    "NotificationMessage",
    "Participation",
    "ParticipationChange",
    "ParticipationStatus",
    "Event",
    "EventFeedback",
    "EventInquiry",
    "EventReview",
    "EventStatus",
    "EventTag",
    "ReviewKind",
    "ReviewStatus",
    "ReviewTag",
    "StudentTodo",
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
