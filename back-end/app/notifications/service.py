"""Business rules for notifications; the only entry point other modules may use."""

from dataclasses import dataclass

from app.models.participation import NoticeKind


@dataclass(frozen=True)
class NoticeData:
    kind: NoticeKind
    subject: str
    body: str
    event_id: int | None = None
