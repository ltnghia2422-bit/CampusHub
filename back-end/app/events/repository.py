"""PostgreSQL persistence for Events (F02, F03), Tags (FR-52), and UC-09 cancellation."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, time
from zoneinfo import ZoneInfo

from sqlalchemy import ColumnElement, delete, func, or_, select, update
from sqlalchemy.orm import Session, aliased

from app.core.store import Tx
from app.events.schemas import (
    EventFilter,
    EventSortBy,
    EventStatus,
    ReviewKind,
    ReviewStatus,
    TagRequestStatus,
)
from app.events.service import EventRecord, ParticipationRecord, ReviewRecord
from app.events.tags import TagRecord, TagRequestRecord, normalize_tag_name
from app.models.events import Event, EventReview, EventTag, ReviewTag, Tag, TagRequest
from app.models.identity import AccountStatus, RequestStatus, User
from app.models.participation import Follow, Participation, ParticipationStatus

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")


class EventCancellationRepository:
    """Transactional persistence for UC-09 cancellation using the caller's Tx."""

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


class SqlAlchemyEventRepository:
    """SQLAlchemy implementation of EventRepositoryProtocol."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def _registered_counts(self, event_ids: list[int]) -> dict[int, int]:
        if not event_ids:
            return {}
        rows = self._session.execute(
            select(Participation.event_id, func.count(Participation.id))
            .where(
                Participation.event_id.in_(event_ids),
                Participation.status == ParticipationStatus.REGISTERED,
            )
            .group_by(Participation.event_id)
        ).all()
        return {int(event_id): int(count) for event_id, count in rows}

    def _tags_by_event(self, event_ids: list[int]) -> dict[int, list[TagRecord]]:
        if not event_ids:
            return {}
        rows = self._session.execute(
            select(EventTag.event_id, Tag)
            .join(Tag, EventTag.tag_id == Tag.id)
            .where(EventTag.event_id.in_(event_ids))
            .order_by(Tag.id)
        ).all()
        result: dict[int, list[TagRecord]] = {eid: [] for eid in event_ids}
        for event_id, tag in rows:
            result[int(event_id)].append(TagRecord(tag.id, tag.name, tag.created_at))
        return result

    def _to_record(
        self,
        row: Event,
        *,
        tags: list[TagRecord],
        registered_count: int,
    ) -> EventRecord:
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
            tags=tags,
            registered_count=registered_count,
        )

    def discover_published(
        self,
        *,
        filter_params: EventFilter,
        now: datetime,
        limit: int,
        offset: int,
    ) -> tuple[list[EventRecord], int]:
        reg_subq = (
            select(
                Participation.event_id.label("event_id"),
                func.count(Participation.id).label("reg_count"),
            )
            .where(Participation.status == ParticipationStatus.REGISTERED)
            .group_by(Participation.event_id)
            .subquery()
        )
        reg_count_expr = func.coalesce(reg_subq.c.reg_count, 0)

        stmt = (
            select(Event, reg_count_expr.label("registered_count"))
            .outerjoin(reg_subq, Event.id == reg_subq.c.event_id)
            .where(Event.status == EventStatus.PUBLISHED)
        )

        if filter_params.q:
            # Treat user input as a literal substring, including the escape character.
            keyword = filter_params.q.replace("!", "!!").replace("%", "!%").replace("_", "!_")
            pattern = f"%{keyword}%"
            stmt = stmt.where(
                or_(
                    Event.title.ilike(pattern, escape="!"),
                    Event.description.ilike(pattern, escape="!"),
                )
            )

        if filter_params.start_date is not None:
            start_dt = datetime.combine(filter_params.start_date, time.min, tzinfo=VN_TZ)
            stmt = stmt.where(Event.starts_at >= start_dt)

        if filter_params.end_date is not None:
            end_dt = datetime.combine(filter_params.end_date, time.max, tzinfo=VN_TZ)
            stmt = stmt.where(Event.starts_at <= end_dt)

        if filter_params.organizer_id is not None:
            stmt = stmt.where(Event.owner_id == filter_params.organizer_id)

        if filter_params.available:
            stmt = stmt.where(Event.cutoff_at > now, Event.capacity > reg_count_expr)

        for tag_id in filter_params.tag_ids:
            tag_exists = (
                select(EventTag.event_id)
                .where(EventTag.event_id == Event.id, EventTag.tag_id == tag_id)
                .exists()
            )
            stmt = stmt.where(tag_exists)

        for tag_name in filter_params.tag_names:
            norm = normalize_tag_name(tag_name)
            name_exists = (
                select(EventTag.event_id)
                .join(Tag, EventTag.tag_id == Tag.id)
                .where(EventTag.event_id == Event.id, func.lower(func.btrim(Tag.name)) == norm)
                .exists()
            )
            stmt = stmt.where(name_exists)

        order: tuple[ColumnElement[int] | ColumnElement[datetime], ...]
        if filter_params.sort_by == EventSortBy.STARTS_AT_DESC:
            order = (Event.starts_at.desc(), Event.id.desc())
        elif filter_params.sort_by == EventSortBy.CREATED_AT_DESC:
            order = (Event.created_at.desc(), Event.id.desc())
        elif filter_params.sort_by == EventSortBy.REMAINING_SEATS_DESC:
            order = (
                (Event.capacity - reg_count_expr).desc(),
                Event.starts_at.asc(),
                Event.id.asc(),
            )
        else:
            order = (Event.starts_at.asc(), Event.id.asc())

        # Count and page events before joining tags so a multi-tag event occupies one slot.
        page = (
            stmt.add_columns(
                func.count().over().label("total"),
                func.row_number().over(order_by=order).label("position"),
            )
            .order_by(*order)
            .limit(limit)
            .offset(offset)
            .subquery()
        )
        paged_event = aliased(Event, page)
        rows = self._session.execute(
            select(paged_event, page.c.registered_count, page.c.total, Tag)
            .outerjoin(EventTag, EventTag.event_id == page.c.id)
            .outerjoin(Tag, Tag.id == EventTag.tag_id)
            .order_by(page.c.position, Tag.id)
        ).all()
        if not rows:
            # An out-of-range page has no row from which to read the window count.
            if offset == 0 and limit > 0:
                return [], 0
            return [], int(
                self._session.scalar(select(func.count()).select_from(stmt.subquery())) or 0
            )

        records: list[EventRecord] = []
        for event, count, _, tag in rows:
            if not records or records[-1].id != event.id:
                records.append(self._to_record(event, tags=[], registered_count=int(count)))
            if tag is not None:
                records[-1].tags.append(TagRecord(tag.id, tag.name, tag.created_at))
        return records, int(rows[0][2])

    def get_event_with_details(self, event_id: int) -> EventRecord | None:
        row = self._session.get(Event, event_id)
        if row is None:
            return None
        tags = self._tags_by_event([row.id]).get(row.id, [])
        reg_count = self._registered_counts([row.id]).get(row.id, 0)
        return self._to_record(row, tags=tags, registered_count=reg_count)

    def get_event_for_update(self, event_id: int) -> EventRecord | None:
        stmt = select(Event).where(Event.id == event_id).with_for_update()
        row = self._session.scalar(stmt.execution_options(populate_existing=True))
        if row is None:
            return None
        tags = self._tags_by_event([row.id]).get(row.id, [])
        reg_count = self._registered_counts([row.id]).get(row.id, 0)
        return self._to_record(row, tags=tags, registered_count=reg_count)

    def get_user_participation(self, event_id: int, user_id: int) -> ParticipationRecord | None:
        row = self._session.scalar(
            select(Participation).where(
                Participation.event_id == event_id,
                Participation.user_id == user_id,
            )
        )
        if row is None:
            return None
        return ParticipationRecord(user_id=row.user_id, status=row.status, cycle_no=row.cycle_no)

    def is_following_organizer(self, user_id: int, organizer_id: int) -> bool:
        exists_stmt = select(
            select(Follow.follower_id)
            .where(Follow.follower_id == user_id, Follow.organizer_id == organizer_id)
            .exists()
        )
        return bool(self._session.scalar(exists_stmt))

    def existing_approved_tag_ids(self, tag_ids: list[int]) -> set[int]:
        if not tag_ids:
            return set()
        rows = self._session.scalars(select(Tag.id).where(Tag.id.in_(tag_ids))).all()
        return {int(tid) for tid in rows}

    def create_draft_event(
        self,
        *,
        owner_id: int,
        title: str,
        description: str,
        location: str,
        starts_at: datetime,
        ends_at: datetime,
        capacity: int,
        cutoff_at: datetime,
        image_url: str | None,
        tag_ids: list[int],
        created_at: datetime,
    ) -> EventRecord:
        row = Event(
            owner_id=owner_id,
            title=title,
            description=description,
            location=location,
            starts_at=starts_at,
            ends_at=ends_at,
            capacity=capacity,
            cutoff_at=cutoff_at,
            image_url=image_url,
            status=EventStatus.DRAFT,
            version=1,
            created_at=created_at,
        )
        self._session.add(row)
        self._session.flush()

        for tag_id in tag_ids:
            self._session.add(EventTag(event_id=row.id, tag_id=tag_id))
        self._session.flush()

        tags = self._tags_by_event([row.id]).get(row.id, [])
        return self._to_record(row, tags=tags, registered_count=0)

    def update_event_direct(
        self,
        event_id: int,
        *,
        title: str,
        description: str,
        location: str,
        starts_at: datetime,
        ends_at: datetime,
        capacity: int,
        cutoff_at: datetime,
        image_url: str | None,
        tag_ids: list[int],
        new_version: int,
    ) -> EventRecord:
        row = self._session.get_one(Event, event_id)
        row.title = title
        row.description = description
        row.location = location
        row.starts_at = starts_at
        row.ends_at = ends_at
        row.capacity = capacity
        row.cutoff_at = cutoff_at
        row.image_url = image_url
        row.version = new_version

        self._session.execute(delete(EventTag).where(EventTag.event_id == event_id))
        for tag_id in tag_ids:
            self._session.add(EventTag(event_id=event_id, tag_id=tag_id))
        self._session.flush()

        tags = self._tags_by_event([event_id]).get(event_id, [])
        reg_count = self._registered_counts([event_id]).get(event_id, 0)
        return self._to_record(row, tags=tags, registered_count=reg_count)

    def has_open_revision(self, event_id: int) -> bool:
        exists_stmt = select(
            select(EventReview.id)
            .where(
                EventReview.event_id == event_id,
                EventReview.status.in_([ReviewStatus.PENDING_REVIEW, ReviewStatus.IN_REVIEW]),
                EventReview.invalidated_at.is_(None),
            )
            .exists()
        )
        return bool(self._session.scalar(exists_stmt))

    def create_event_review(
        self,
        *,
        event_id: int,
        kind: ReviewKind,
        base_event_version: int,
        title: str,
        description: str,
        location: str,
        starts_at: datetime,
        ends_at: datetime,
        capacity: int,
        cutoff_at: datetime,
        image_url: str | None,
        tag_ids: list[int],
        submitted_at: datetime,
    ) -> ReviewRecord:
        review = EventReview(
            event_id=event_id,
            kind=kind,
            status=ReviewStatus.PENDING_REVIEW,
            base_event_version=base_event_version,
            version=1,
            proposed_title=title,
            proposed_description=description,
            proposed_location=location,
            proposed_starts_at=starts_at,
            proposed_ends_at=ends_at,
            proposed_capacity=capacity,
            proposed_cutoff_at=cutoff_at,
            proposed_image_url=image_url,
            submitted_at=submitted_at,
        )
        self._session.add(review)
        self._session.flush()

        for tag_id in tag_ids:
            self._session.add(ReviewTag(review_id=review.id, tag_id=tag_id))
        self._session.flush()

        return ReviewRecord(
            id=review.id,
            event_id=review.event_id,
            kind=ReviewKind(review.kind),
            status=ReviewStatus(review.status),
            decision_note=review.decision_note,
            decided_at=review.decided_at,
        )

    def mark_event_pending_approval(self, event_id: int, *, new_version: int) -> None:
        row = self._session.get_one(Event, event_id)
        row.status = EventStatus.PENDING_APPROVAL
        row.version = new_version
        self._session.flush()

    def delete_draft_event(self, event_id: int) -> None:
        self._session.execute(delete(EventTag).where(EventTag.event_id == event_id))
        self._session.execute(delete(Event).where(Event.id == event_id))
        self._session.flush()

    def list_owner_events(
        self, owner_id: int, status: EventStatus | None = None
    ) -> list[tuple[EventRecord, ReviewRecord | None]]:
        stmt = select(Event).where(Event.owner_id == owner_id)
        if status is not None:
            stmt = stmt.where(Event.status == status)
        stmt = stmt.order_by(Event.starts_at.desc(), Event.id.desc())
        rows = list(self._session.scalars(stmt).all())
        if not rows:
            return []

        event_ids = [r.id for r in rows]
        tags_map = self._tags_by_event(event_ids)
        reg_map = self._registered_counts(event_ids)

        reviews = list(
            self._session.scalars(
                select(EventReview)
                .where(EventReview.event_id.in_(event_ids))
                .order_by(EventReview.submitted_at.desc(), EventReview.id.desc())
            ).all()
        )
        latest_review_by_event: dict[int, ReviewRecord] = {}
        for rev in reviews:
            if rev.event_id not in latest_review_by_event:
                latest_review_by_event[rev.event_id] = ReviewRecord(
                    id=rev.id,
                    event_id=rev.event_id,
                    kind=ReviewKind(rev.kind),
                    status=ReviewStatus(rev.status),
                    decision_note=rev.decision_note,
                    decided_at=rev.decided_at,
                )

        return [
            (
                self._to_record(
                    row,
                    tags=tags_map.get(row.id, []),
                    registered_count=reg_map.get(row.id, 0),
                ),
                latest_review_by_event.get(row.id),
            )
            for row in rows
        ]

    def count_owner_events(self, owner_id: int) -> int:
        return int(
            self._session.scalar(select(func.count(Event.id)).where(Event.owner_id == owner_id))
            or 0
        )

    def commit(self) -> None:
        self._session.commit()


class SqlAlchemyTagRepository:
    """SQLAlchemy implementation of TagRepositoryProtocol."""

    def __init__(self, session: Session) -> None:
        self._session = session

    @staticmethod
    def _to_tag_record(row: Tag) -> TagRecord:
        return TagRecord(id=row.id, name=row.name, created_at=row.created_at)

    @staticmethod
    def _to_request_record(row: TagRequest) -> TagRequestRecord:
        return TagRequestRecord(
            id=row.id,
            proposer_id=row.proposer_id,
            proposed_name=row.proposed_name,
            status=TagRequestStatus(row.status),
            submitted_at=row.submitted_at,
            decided_by=row.decided_by,
            decision_note=row.decision_note,
            decided_at=row.decided_at,
            approved_tag_id=row.approved_tag_id,
        )

    def list_approved_tags(self) -> list[TagRecord]:
        rows = self._session.scalars(select(Tag).order_by(Tag.name.asc(), Tag.id.asc())).all()
        return [self._to_tag_record(r) for r in rows]

    def get_tag_by_id(self, tag_id: int) -> TagRecord | None:
        row = self._session.get(Tag, tag_id)
        return self._to_tag_record(row) if row is not None else None

    def find_tag_by_normalized_name(self, normalized_name: str) -> TagRecord | None:
        row = self._session.scalar(
            select(Tag).where(func.lower(func.btrim(Tag.name)) == normalized_name)
        )
        return self._to_tag_record(row) if row is not None else None

    def create_tag(self, name: str, created_at: datetime) -> TagRecord:
        row = Tag(name=name, created_at=created_at)
        self._session.add(row)
        self._session.flush()
        return self._to_tag_record(row)

    def update_tag(self, tag_id: int, *, name: str) -> TagRecord:
        row = self._session.get_one(Tag, tag_id)
        row.name = name
        self._session.flush()
        return self._to_tag_record(row)

    def delete_tag(self, tag_id: int) -> None:
        self._session.execute(delete(EventTag).where(EventTag.tag_id == tag_id))
        self._session.execute(delete(Tag).where(Tag.id == tag_id))
        self._session.flush()

    def list_admin_user_ids(self) -> list[int]:
        rows = self._session.scalars(
            select(User.id).where(
                User.admin_enabled.is_(True),
                User.status == AccountStatus.ACTIVE,
            )
        ).all()
        return [int(uid) for uid in rows]

    def has_pending_request(self, proposer_id: int, normalized_name: str) -> bool:
        exists_stmt = select(
            select(TagRequest.id)
            .where(
                TagRequest.proposer_id == proposer_id,
                TagRequest.status == RequestStatus.PENDING,
                func.lower(func.btrim(TagRequest.proposed_name)) == normalized_name,
            )
            .exists()
        )
        return bool(self._session.scalar(exists_stmt))

    def create_tag_request(
        self, proposer_id: int, proposed_name: str, submitted_at: datetime
    ) -> TagRequestRecord:
        row = TagRequest(
            proposer_id=proposer_id,
            proposed_name=proposed_name,
            status=RequestStatus.PENDING,
            submitted_at=submitted_at,
        )
        self._session.add(row)
        self._session.flush()
        return self._to_request_record(row)

    def list_tag_requests(self, status: TagRequestStatus | None = None) -> list[TagRequestRecord]:
        stmt = select(TagRequest)
        if status is not None:
            stmt = stmt.where(TagRequest.status == status)
        stmt = stmt.order_by(TagRequest.submitted_at.desc(), TagRequest.id.desc())
        rows = self._session.scalars(stmt).all()
        return [self._to_request_record(r) for r in rows]

    def get_tag_request_for_update(self, request_id: int) -> TagRequestRecord | None:
        stmt = select(TagRequest).where(TagRequest.id == request_id).with_for_update()
        row = self._session.scalar(stmt.execution_options(populate_existing=True))
        return self._to_request_record(row) if row is not None else None

    def update_tag_request_decision(
        self,
        request_id: int,
        *,
        status: TagRequestStatus,
        decided_by: int,
        decision_note: str,
        decided_at: datetime,
        approved_tag_id: int | None,
    ) -> TagRequestRecord:
        row = self._session.get_one(TagRequest, request_id)
        row.status = status
        row.decided_by = decided_by
        row.decision_note = decision_note
        row.decided_at = decided_at
        row.approved_tag_id = approved_tag_id
        self._session.flush()
        return self._to_request_record(row)

    def commit(self) -> None:
        self._session.commit()
