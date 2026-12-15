"""PostgreSQL persistence for UC-09. All writes use the caller's transaction."""

from dataclasses import replace
from datetime import datetime

from sqlalchemy import select, update

from app.core.store import Tx
from app.events.schemas import EventStatus
from app.events.service import EventRecord
from app.events.tags import TagRecord
from app.models.events import Event, EventReview, EventTag, ReviewKind, ReviewStatus, Tag


class EventCancellationRepository:
    def lock_event(self, tx: Tx, event_id: int) -> EventRecord | None:
        stmt = select(Event).where(Event.id == event_id).with_for_update()
        row = tx.session.scalar(stmt.execution_options(populate_existing=True))
        if row is None:
            return None
        tags = tx.session.scalars(
            select(Tag).join(EventTag).where(EventTag.event_id == event_id).order_by(Tag.id)
        )
        return EventRecord(
            id=row.id,
            owner_id=row.owner_id,
            title=row.title,
            description=row.description,
            location=row.location,
            starts_at=row.starts_at,
            ends_at=row.ends_at,
            capacity=row.capacity,
            cutoff_at=row.cutoff_at,
            image_url=row.image_url,
            status=EventStatus(row.status),
            version=row.version,
            cancellation_reason=row.cancellation_reason,
            cancelled_at=row.cancelled_at,
            created_at=row.created_at,
            tags=[TagRecord(tag.id, tag.name, tag.created_at) for tag in tags],
        )

    def mark_cancelled(self, tx: Tx, event: EventRecord, reason: str, now: datetime) -> EventRecord:
        """The event is already locked. Invalidating a revision is not an admin decision."""
        row = tx.session.get_one(Event, event.id)
        row.status = EventStatus.CANCELLED
        row.version += 1
        row.cancellation_reason = reason
        row.cancelled_at = now
        tx.session.execute(
            update(EventReview)
            .where(
                EventReview.event_id == event.id,
                EventReview.kind == ReviewKind.PUBLISHED_REVISION,
                EventReview.status.in_([ReviewStatus.PENDING_REVIEW, ReviewStatus.IN_REVIEW]),
                EventReview.invalidated_at.is_(None),
            )
            .values(invalidated_at=now)
        )
        tx.session.flush()
        return replace(
            event,
            status=EventStatus.CANCELLED,
            version=row.version,
            cancellation_reason=reason,
            cancelled_at=now,
            registered_count=0,
        )
