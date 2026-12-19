"""F07 Admin event review persistence and business rules (PA3 CMP-03 §4.3.6)."""

from datetime import datetime

from sqlalchemy import ColumnElement, delete, func, insert, select, update

from app.auth.principal import Principal
from app.auth.service import IdentityService
from app.core.clock import Clock
from app.core.errors import ConflictError, NotFoundError
from app.core.store import SQLAlchemyStore, Tx, transaction
from app.events.review_schemas import (
    EventSnapshot,
    ReviewDecisionResponse,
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
from app.models.participation import NoticeKind, Participation, ParticipationStatus
from app.notifications.service import NoticeData, NotificationService

_OPEN_REVIEW_STATUSES: frozenset[str] = frozenset(
    {ReviewStatus.PENDING_REVIEW.value, ReviewStatus.IN_REVIEW.value}
)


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
        include_decided: bool,
        offset: int,
        limit: int,
    ) -> tuple[list[tuple[EventReview, Event, User]], int]:
        filters: list[ColumnElement[bool]] = []
        if not include_invalidated:
            filters.append(EventReview.invalidated_at.is_(None))
        if status is not None:
            filters.append(EventReview.status == status.value)
        elif not include_decided:
            filters.append(EventReview.status.in_(tuple(_OPEN_REVIEW_STATUSES)))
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

    def find_review_event_id(self, tx: Tx, review_id: int) -> int | None:
        return tx.session.scalar(select(EventReview.event_id).where(EventReview.id == review_id))

    def lock_event(self, tx: Tx, event_id: int) -> Event | None:
        statement = (
            select(Event)
            .where(Event.id == event_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return tx.session.scalar(statement)

    def lock_review(self, tx: Tx, review_id: int) -> EventReview | None:
        statement = (
            select(EventReview)
            .where(EventReview.id == review_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return tx.session.scalar(statement)

    def registered_user_ids(self, tx: Tx, event_id: int) -> set[int]:
        statement = select(Participation.user_id).where(
            Participation.event_id == event_id,
            Participation.status == ParticipationStatus.REGISTERED.value,
        )
        return set(tx.session.scalars(statement).all())

    def replace_event_tags_from_review(self, tx: Tx, event_id: int, review_id: int) -> None:
        proposed_tag_ids = list(
            tx.session.scalars(
                select(ReviewTag.tag_id)
                .where(ReviewTag.review_id == review_id)
                .order_by(ReviewTag.tag_id.asc())
            ).all()
        )
        tx.session.execute(delete(EventTag).where(EventTag.event_id == event_id))
        if proposed_tag_ids:
            tx.session.execute(
                insert(EventTag),
                [{"event_id": event_id, "tag_id": tag_id} for tag_id in proposed_tag_ids],
            )

    def apply_proposed_fields(
        self,
        tx: Tx,
        event: Event,
        review: EventReview,
        *,
        new_status: EventStatus,
    ) -> None:
        event.title = review.proposed_title
        event.description = review.proposed_description
        event.location = review.proposed_location
        event.starts_at = review.proposed_starts_at
        event.ends_at = review.proposed_ends_at
        event.capacity = review.proposed_capacity
        event.cutoff_at = review.proposed_cutoff_at
        event.image_url = review.proposed_image_url
        event.status = new_status.value
        event.version += 1
        self.replace_event_tags_from_review(tx, event.id, review.id)

    def mark_event_rejected(self, event: Event) -> None:
        event.status = EventStatus.REJECTED.value
        event.version += 1

    def finalize_review(
        self,
        tx: Tx,
        review: EventReview,
        *,
        status: ReviewStatus,
        reviewer_id: int,
        note: str,
        decided_at: datetime,
    ) -> None:
        review.status = status.value
        review.reviewer_id = reviewer_id
        review.decision_note = note
        review.decided_at = decided_at
        review.version += 1
        tx.session.flush()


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
        include_decided: bool = False,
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
                include_decided=include_decided,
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

    def decide_review(
        self,
        principal: Principal,
        review_id: int,
        *,
        expected_version: int,
        approve: bool,
        note: str,
    ) -> ReviewDecisionResponse:
        """FR-47..49, BR-05, #108: atomic decision with lock order events -> event_reviews."""
        cleaned_note = note.strip()
        if not cleaned_note:
            raise ConflictError("Decision note must not be blank.", code="invalid_note")

        with transaction(self._store) as tx:
            self._identity.require_admin(tx, principal)
            event_id = self._repo.find_review_event_id(tx, review_id)
            if event_id is None:
                raise NotFoundError("Review attempt not found.")

            # Mandatory deadlock-safe lock order (#108, PA3 §4.3.6): events -> event_reviews.
            event = self._repo.lock_event(tx, event_id)
            if event is None:
                raise NotFoundError("Event not found.")
            review = self._repo.lock_review(tx, review_id)
            if review is None:
                raise NotFoundError("Review attempt not found.")

            # Recheck Admin permission AFTER acquiring locks (auth/readme.md §5).
            self._identity.require_admin(tx, principal)

            if review.invalidated_at is not None:
                raise ConflictError(
                    "Review attempt has been invalidated.", code="review_invalidated"
                )
            if review.status not in _OPEN_REVIEW_STATUSES:
                raise ConflictError(
                    "Review attempt has already been decided.", code="review_conflict"
                )
            if review.version != expected_version:
                raise ConflictError("Review version conflict.", code="review_conflict")

            now = self._clock.now()
            kind = ReviewKind(review.kind)

            if approve:
                self._apply_approval(tx, event, review, kind, principal.user_id, cleaned_note, now)
            else:
                self._apply_rejection(tx, event, review, kind, principal.user_id, cleaned_note, now)

            return ReviewDecisionResponse.of(
                review_id=review.id,
                event_id=event.id,
                kind=kind,
                review_status=ReviewStatus(review.status),
                review_version=review.version,
                event_status=EventStatus(event.status),
                event_version=event.version,
                decision_note=cleaned_note,
                decided_at=now,
            )

    def _apply_approval(
        self,
        tx: Tx,
        event: Event,
        review: EventReview,
        kind: ReviewKind,
        reviewer_id: int,
        note: str,
        now: datetime,
    ) -> None:
        if kind == ReviewKind.INITIAL_SUBMISSION:
            if event.status != EventStatus.PENDING_APPROVAL.value:
                raise ConflictError(
                    "Event is no longer pending initial approval.", code="event_state_conflict"
                )
            if now >= review.proposed_cutoff_at:
                raise ConflictError("Registration cutoff has already passed.", code="cutoff_passed")
            self._repo.apply_proposed_fields(tx, event, review, new_status=EventStatus.PUBLISHED)
            self._repo.finalize_review(
                tx,
                review,
                status=ReviewStatus.APPROVED,
                reviewer_id=reviewer_id,
                note=note,
                decided_at=now,
            )
            self._notifications.record_outcome(
                tx,
                outcome_key=f"review:{review.id}:N5",
                recipients={event.owner_id},
                notice=NoticeData(
                    kind=NoticeKind.N5,
                    event_id=event.id,
                    subject=f"Event approved: {event.title}",
                    body=f"Your event '{event.title}' was approved and published. Note: {note}",
                ),
            )
            follower_ids = self._notifications.eligible_follower_ids(tx, event.owner_id)
            self._notifications.record_outcome(
                tx,
                outcome_key=f"event_first_publish:{event.id}:N7",
                recipients=follower_ids,
                notice=NoticeData(
                    kind=NoticeKind.N7,
                    event_id=event.id,
                    subject=f"New event published: {event.title}",
                    body=f"An organizer you follow published a new event: '{event.title}'.",
                ),
            )
            return

        if event.status != EventStatus.PUBLISHED.value:
            raise ConflictError(
                "Event is no longer published for revision approval.",
                code="event_state_conflict",
            )
        if now >= event.cutoff_at or now >= review.proposed_cutoff_at:
            raise ConflictError("Registration cutoff has already passed.", code="cutoff_passed")
        registered_ids = self._repo.registered_user_ids(tx, event.id)
        if review.proposed_capacity < len(registered_ids):
            raise ConflictError(
                "Proposed capacity is below current registered participants.",
                code="capacity_below_registered",
            )
        self._repo.apply_proposed_fields(tx, event, review, new_status=EventStatus.PUBLISHED)
        self._repo.finalize_review(
            tx,
            review,
            status=ReviewStatus.APPROVED,
            reviewer_id=reviewer_id,
            note=note,
            decided_at=now,
        )
        self._notifications.record_outcome(
            tx,
            outcome_key=f"review:{review.id}:N5",
            recipients={event.owner_id},
            notice=NoticeData(
                kind=NoticeKind.N5,
                event_id=event.id,
                subject=f"Revision approved: {event.title}",
                body=f"Your revision for '{event.title}' was approved. Note: {note}",
            ),
        )
        self._notifications.record_outcome(
            tx,
            outcome_key=f"review:{review.id}:N3",
            recipients=registered_ids,
            notice=NoticeData(
                kind=NoticeKind.N3,
                event_id=event.id,
                subject=f"Event updated: {event.title}",
                body=(
                    f"Details for '{event.title}' have been updated. "
                    "Please review the latest schedule."
                ),
            ),
        )

    def _apply_rejection(
        self,
        tx: Tx,
        event: Event,
        review: EventReview,
        kind: ReviewKind,
        reviewer_id: int,
        note: str,
        now: datetime,
    ) -> None:
        if kind == ReviewKind.INITIAL_SUBMISSION:
            if event.status != EventStatus.PENDING_APPROVAL.value:
                raise ConflictError(
                    "Event is no longer pending initial approval.", code="event_state_conflict"
                )
            self._repo.mark_event_rejected(event)
        elif event.status != EventStatus.PUBLISHED.value:
            raise ConflictError(
                "Event is no longer published for revision review.",
                code="event_state_conflict",
            )

        self._repo.finalize_review(
            tx,
            review,
            status=ReviewStatus.REJECTED,
            reviewer_id=reviewer_id,
            note=note,
            decided_at=now,
        )
        self._notifications.record_outcome(
            tx,
            outcome_key=f"review:{review.id}:N6",
            recipients={event.owner_id},
            notice=NoticeData(
                kind=NoticeKind.N6,
                event_id=event.id,
                subject=f"Review rejected: {event.title}",
                body=f"Your submission for '{event.title}' was rejected. Note: {note}",
            ),
        )
