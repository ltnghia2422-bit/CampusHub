"""Events module public exports (F02, F03, FR-52)."""

from app.events.router import router
from app.events.service import EventService
from app.events.tags import DEFAULT_TAGS, TagService

__all__ = ["DEFAULT_TAGS", "EventService", "TagService", "router"]
