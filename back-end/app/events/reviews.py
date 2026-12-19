"""F07 Admin event review persistence and business rules (PA3 CMP-03 §4.3.6)."""

from sqlalchemy import ColumnElement, func, select, update

from app.auth.principal import Principal
from app.auth.service import IdentityService
from app.core.clock import Clock
from app.core.errors import NotFoundError
from app.core.store import SQLAlchemyStore, Tx, transaction
from app.events.review_schemas import (
    EventSnapshot,
    ReviewDetailResponse,
    ReviewHistoryItem,
    ReviewQueueItem,
    ReviewQueueResponse,
    TagSummary,
)
from app.models.events import (
    Event,
    EventReview,
    EventStatus,
    EventTag,
    ReviewKind,
    ReviewStatus,
    ReviewTag,
    Tag,
)
from app.models.identity import User
from app.notifications.service import NotificationService


class EventReviewRepository:
    """SQLAlchemy persistence for ``event_reviews`` and review decisions.

    All methods execute on the caller's ``Tx.session`` and never commit or roll back.
    """

    def queue_page(
        self,
        tx: Tx,
        *,
        status: ReviewStatus | None,
        kind: ReviewKind | None,
        include_invalidated: bool,
        offset: int,
        limit: int,
    ) -> tuple[list[tuple[EventReview, Event, User]], int]:
        filters: list[ColumnElement[bool]] = []
        if not include_invalidated:
            filters.append(EventReview.invalidated_at.is_(None))
        if status is not None:
            filters.append(EventReview.status == status.value)
        if kind is not None:
            filters.append(EventReview.kind == kind.value)

        total = int(
            tx.session.scalar(select(func.count()).select_from(EventReview).where(*filters)) or 0
        )
        statement = (
            select(EventReview, Event, User)
            .join(Event, Event.id == EventReview.event_id)
            .join(User, User.id == Event.owner_id)
            .where(*filters)
            .order_by(EventReview.submitted_at.asc(), EventReview.id.asc())
            .offset(offset)
            .limit(limit)
        )
        rows = [(row[0], row[1], row[2]) for row in tx.session.execute(statement).all()]
        return rows, total

    def mark_in_review_if_pending(self, tx: Tx, review_id: int) -> None:
        """Non-exclusive InReview mark; does not bump ``version`` (PA3 §4.3.6)."""
        statement = (
            update(EventReview)
            .where(
                EventReview.id == review_id,
                EventReview.status == ReviewStatus.PENDING_REVIEW.value,
                EventReview.invalidated_at.is_(None),
            )
            .values(status=ReviewStatus.IN_REVIEW.value)
        )
        tx.session.execute(statement)

    def get_review_with_context(
        self, tx: Tx, review_id: int
    ) -> tuple[EventReview, Event, User] | None:
        statement = (
            select(EventReview, Event, User)
            .join(Event, Event.id == EventReview.event_id)
            .join(User, User.id == Event.owner_id)
            .where(EventReview.id == review_id)
            .execution_options(populate_existing=True)
        )
        row = tx.session.execute(statement).one_or_none()
        if row is None:
            return None
        return (row[0], row[1], row[2])

    def list_event_tags(self, tx: Tx, event_id: int) -> list[Tag]:
        statement = (
            select(Tag)
            .join(EventTag, EventTag.tag_id == Tag.id)
            .where(EventTag.event_id == event_id)
            .order_by(Tag.id.asc())
        )
        return list(tx.session.scalars(statement).all())

    def list_review_tags(self, tx: Tx, review_id: int) -> list[Tag]:
        statement = (
            select(Tag)
            .join(ReviewTag, ReviewTag.tag_id == Tag.id)
            .where(ReviewTag.review_id == review_id)
            .order_by(Tag.id.asc())
        )
        return list(tx.session.scalars(statement).all())

    def list_review_history(self, tx: Tx, event_id: int) -> list[tuple[EventReview, str | None]]:
        statement = (
            select(EventReview, User.full_name)
            .outerjoin(User, User.id == EventReview.reviewer_id)
            .where(EventReview.event_id == event_id)
            .order_by(EventReview.submitted_at.asc(), EventReview.id.asc())
        )
        return [(row[0], row[1]) for row in tx.session.execute(statement).all()]


class EventReviewService:
    """Admin review queue, inspection, and atomic approval/rejection service (UC-18)."""

    def __init__(
        self,
        store: SQLAlchemyStore,
        repo: EventReviewRepository,
        identity: IdentityService,
        notifications: NotificationService,
        clock: Clock,
    ) -> None:
        self._store = store
        self._repo = repo
        self._identity = identity
        self._notifications = notifications
        self._clock = clock

    def review_queue(
        self,
        principal: Principal,
        *,
        status: ReviewStatus | None = None,
        kind: ReviewKind | None = None,
        include_invalidated: bool = False,
        page: int = 1,
        page_size: int = 10,
    ) -> ReviewQueueResponse:
        """FR-45: Admin review queue ordered FIFO (submitted_at ASC, id ASC)."""
        offset = (page - 1) * page_size
        with transaction(self._store) as tx:
            self._identity.require_admin(tx, principal)
            rows, total = self._repo.queue_page(
                tx,
                status=status,
                kind=kind,
                include_invalidated=include_invalidated,
                offset=offset,
                limit=page_size,
            )
            items = [
                ReviewQueueItem.of(
                    review_id=review.id,
                    event_id=review.event_id,
                    kind=ReviewKind(review.kind),
                    status=ReviewStatus(review.status),
                    version=review.version,
                    base_event_version=review.base_event_version,
                    proposed_title=review.proposed_title,
                    event_status=EventStatus(event.status),
                    owner_id=owner.id,
                    owner_name=owner.full_name,
                    owner_email=owner.email,
                    submitted_at=review.submitted_at,
                    invalidated_at=review.invalidated_at,
                )
                for review, event, owner in rows
            ]
        return ReviewQueueResponse(items=items, page=page, page_size=page_size, total=total)

    def review_details(
        self,
        principal: Principal,
        review_id: int,
        *,
        mark_in_review: bool = False,
    ) -> ReviewDetailResponse:
        """FR-46: Admin inspection comparing current approved fields against proposed fields."""
        with transaction(self._store) as tx:
            self._identity.require_admin(tx, principal)
            if mark_in_review:
                self._repo.mark_in_review_if_pending(tx, review_id)
            found = self._repo.get_review_with_context(tx, review_id)
            if found is None:
                raise NotFoundError("Review attempt not found.")
            review, event, owner = found
            current_tags = [
                TagSummary(id=tag.id, name=tag.name)
                for tag in self._repo.list_event_tags(tx, event.id)
            ]
            proposed_tags = [
                TagSummary(id=tag.id, name=tag.name)
                for tag in self._repo.list_review_tags(tx, review.id)
            ]
            history_rows = self._repo.list_review_history(tx, event.id)
            history = [
                ReviewHistoryItem.of(
                    review_id=item.id,
                    kind=ReviewKind(item.kind),
                    status=ReviewStatus(item.status),
                    submitted_at=item.submitted_at,
                    reviewer_id=item.reviewer_id,
                    reviewer_name=reviewer_name,
                    decision_note=item.decision_note,
                    decided_at=item.decided_at,
                    invalidated_at=item.invalidated_at,
                )
                for item, reviewer_name in history_rows
            ]
            return ReviewDetailResponse.of(
                review_id=review.id,
                event_id=review.event_id,
                kind=ReviewKind(review.kind),
                status=ReviewStatus(review.status),
                version=review.version,
                base_event_version=review.base_event_version,
                event_status=EventStatus(event.status),
                owner_id=owner.id,
                owner_name=owner.full_name,
                owner_email=owner.email,
                submitted_at=review.submitted_at,
                reviewer_id=review.reviewer_id,
                decision_note=review.decision_note,
                decided_at=review.decided_at,
                invalidated_at=review.invalidated_at,
                current_event=EventSnapshot.of(
                    title=event.title,
                    description=event.description,
                    location=event.location,
                    starts_at=event.starts_at,
                    ends_at=event.ends_at,
                    capacity=event.capacity,
                    cutoff_at=event.cutoff_at,
                    image_url=event.image_url,
                    tags=current_tags,
                ),
                proposed_event=EventSnapshot.of(
                    title=review.proposed_title,
                    description=review.proposed_description,
                    location=review.proposed_location,
                    starts_at=review.proposed_starts_at,
                    ends_at=review.proposed_ends_at,
                    capacity=review.proposed_capacity,
                    cutoff_at=review.proposed_cutoff_at,
                    image_url=review.proposed_image_url,
                    tags=proposed_tags,
                ),
                history=history,
            )
