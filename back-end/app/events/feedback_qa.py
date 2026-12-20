"""Repository and business logic for F12-A (Event Feedback) and F12-B (Event Q&A)."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from sqlalchemy import select

from app.auth.principal import Principal
from app.core.clock import Clock
from app.core.errors import ConflictError, ForbiddenError, NotFoundError
from app.core.store import TransactionalStore, Tx, transaction
from app.events.feedback_qa_schemas import (
    FeedbackCreate,
    FeedbackItem,
    FeedbackListResponse,
    InquiryAnswerRequest,
    InquiryCreate,
    InquiryItem,
    InquiryListResponse,
)
from app.models.events import Event, EventStatus
from app.models.feedback_qa import EventFeedback, EventInquiry
from app.models.participation import NoticeKind, Participation, ParticipationStatus
from app.notifications.service import NoticeData


@dataclass(frozen=True)
class EventBrief:
    id: int
    owner_id: int
    title: str
    status: EventStatus
    ends_at: datetime


@dataclass(frozen=True)
class FeedbackRow:
    id: int
    event_id: int
    user_id: int
    rating: int
    comment: str | None
    created_at: datetime


@dataclass(frozen=True)
class InquiryRow:
    id: int
    event_id: int
    asker_id: int
    question: str
    answer: str | None
    answered_by: int | None
    created_at: datetime
    answered_at: datetime | None


class FeedbackQaIdentity(Protocol):
    def require_active(self, tx: Tx, principal: Principal) -> None: ...

    def require_owner(self, tx: Tx, principal: Principal, owner_id: int) -> None: ...


class FeedbackQaNotifications(Protocol):
    def record_outcome(
        self,
        tx: Tx,
        outcome_key: str,
        recipients: Collection[int],
        notice: NoticeData,
    ) -> None: ...


class FeedbackQaRepositoryProtocol(Protocol):
    def get_event(self, tx: Tx, event_id: int) -> EventBrief | None: ...

    def has_attended_participation(self, tx: Tx, event_id: int, user_id: int) -> bool: ...

    def has_feedback(self, tx: Tx, event_id: int, user_id: int) -> bool: ...

    def create_feedback(
        self,
        tx: Tx,
        *,
        event_id: int,
        user_id: int,
        rating: int,
        comment: str | None,
        created_at: datetime,
    ) -> FeedbackRow: ...

    def list_feedbacks(self, tx: Tx, event_id: int) -> list[FeedbackRow]: ...

    def create_inquiry(
        self,
        tx: Tx,
        *,
        event_id: int,
        asker_id: int,
        question: str,
        created_at: datetime,
    ) -> InquiryRow: ...

    def list_inquiries(self, tx: Tx, event_id: int) -> list[InquiryRow]: ...

    def get_inquiry_for_update(self, tx: Tx, inquiry_id: int) -> InquiryRow | None: ...

    def save_inquiry_answer(
        self,
        tx: Tx,
        *,
        inquiry_id: int,
        answer: str,
        answered_by: int,
        answered_at: datetime,
    ) -> InquiryRow: ...


class SqlAlchemyFeedbackQaRepository:
    """SQLAlchemy persistence for event_feedbacks and event_inquiries."""

    def get_event(self, tx: Tx, event_id: int) -> EventBrief | None:
        row = tx.session.get(Event, event_id)
        if row is None:
            return None
        return EventBrief(
            id=row.id,
            owner_id=row.owner_id,
            title=row.title,
            status=EventStatus(row.status),
            ends_at=row.ends_at,
        )

    def has_attended_participation(self, tx: Tx, event_id: int, user_id: int) -> bool:
        stmt = select(Participation.id).where(
            Participation.event_id == event_id,
            Participation.user_id == user_id,
            Participation.status == ParticipationStatus.REGISTERED,
            Participation.attended_at.is_not(None),
        )
        return tx.session.scalar(stmt) is not None

    def has_feedback(self, tx: Tx, event_id: int, user_id: int) -> bool:
        stmt = select(EventFeedback.id).where(
            EventFeedback.event_id == event_id,
            EventFeedback.user_id == user_id,
        )
        return tx.session.scalar(stmt) is not None

    def create_feedback(
        self,
        tx: Tx,
        *,
        event_id: int,
        user_id: int,
        rating: int,
        comment: str | None,
        created_at: datetime,
    ) -> FeedbackRow:
        row = EventFeedback(
            event_id=event_id,
            user_id=user_id,
            rating=rating,
            comment=comment,
            created_at=created_at,
        )
        tx.session.add(row)
        tx.session.flush()
        return FeedbackRow(
            id=row.id,
            event_id=row.event_id,
            user_id=row.user_id,
            rating=row.rating,
            comment=row.comment,
            created_at=row.created_at,
        )

    def list_feedbacks(self, tx: Tx, event_id: int) -> list[FeedbackRow]:
        rows = tx.session.scalars(
            select(EventFeedback)
            .where(EventFeedback.event_id == event_id)
            .order_by(EventFeedback.created_at.desc(), EventFeedback.id.desc())
        ).all()
        return [
            FeedbackRow(
                id=r.id,
                event_id=r.event_id,
                user_id=r.user_id,
                rating=r.rating,
                comment=r.comment,
                created_at=r.created_at,
            )
            for r in rows
        ]

    def create_inquiry(
        self,
        tx: Tx,
        *,
        event_id: int,
        asker_id: int,
        question: str,
        created_at: datetime,
    ) -> InquiryRow:
        row = EventInquiry(
            event_id=event_id,
            asker_id=asker_id,
            question=question,
            created_at=created_at,
        )
        tx.session.add(row)
        tx.session.flush()
        return InquiryRow(
            id=row.id,
            event_id=row.event_id,
            asker_id=row.asker_id,
            question=row.question,
            answer=row.answer,
            answered_by=row.answered_by,
            created_at=row.created_at,
            answered_at=row.answered_at,
        )

    def list_inquiries(self, tx: Tx, event_id: int) -> list[InquiryRow]:
        rows = tx.session.scalars(
            select(EventInquiry)
            .where(EventInquiry.event_id == event_id)
            .order_by(EventInquiry.created_at.desc(), EventInquiry.id.desc())
        ).all()
        return [
            InquiryRow(
                id=r.id,
                event_id=r.event_id,
                asker_id=r.asker_id,
                question=r.question,
                answer=r.answer,
                answered_by=r.answered_by,
                created_at=r.created_at,
                answered_at=r.answered_at,
            )
            for r in rows
        ]

    def get_inquiry_for_update(self, tx: Tx, inquiry_id: int) -> InquiryRow | None:
        stmt = select(EventInquiry).where(EventInquiry.id == inquiry_id).with_for_update()
        row = tx.session.scalar(stmt.execution_options(populate_existing=True))
        if row is None:
            return None
        return InquiryRow(
            id=row.id,
            event_id=row.event_id,
            asker_id=row.asker_id,
            question=row.question,
            answer=row.answer,
            answered_by=row.answered_by,
            created_at=row.created_at,
            answered_at=row.answered_at,
        )

    def save_inquiry_answer(
        self,
        tx: Tx,
        *,
        inquiry_id: int,
        answer: str,
        answered_by: int,
        answered_at: datetime,
    ) -> InquiryRow:
        row = tx.session.get_one(EventInquiry, inquiry_id)
        row.answer = answer
        row.answered_by = answered_by
        row.answered_at = answered_at
        tx.session.flush()
        return InquiryRow(
            id=row.id,
            event_id=row.event_id,
            asker_id=row.asker_id,
            question=row.question,
            answer=row.answer,
            answered_by=row.answered_by,
            created_at=row.created_at,
            answered_at=row.answered_at,
        )


class FeedbackQaService:
    """Service for F12-A (Event Feedback) and F12-B (Event Q&A)."""

    def __init__(
        self,
        store: TransactionalStore[Tx],
        repo: FeedbackQaRepositoryProtocol,
        identity: FeedbackQaIdentity,
        notifications: FeedbackQaNotifications,
        clock: Clock,
    ) -> None:
        self._store = store
        self._repo = repo
        self._identity = identity
        self._notifications = notifications
        self._clock = clock

    # ---- F12-A: Event Feedback (FR-64, FR-64.1) ----
    def submit_feedback(
        self,
        principal: Principal,
        event_id: int,
        payload: FeedbackCreate,
    ) -> FeedbackItem:
        with transaction(self._store) as tx:
            self._identity.require_active(tx, principal)
            event = self._repo.get_event(tx, event_id)
            if event is None:
                raise NotFoundError("Event not found.", code="event_not_found")
            if event.status != EventStatus.PUBLISHED:
                raise ConflictError(
                    "Feedback is only allowed for Published events.",
                    code="event_not_published",
                )
            now = self._clock.now()
            if now <= event.ends_at:
                raise ConflictError(
                    "Feedback can only be submitted after the event has ended.",
                    code="event_not_ended",
                )
            if not self._repo.has_attended_participation(tx, event_id, principal.user_id):
                raise ForbiddenError(
                    "Only registered and attended participants can submit feedback.",
                    code="attendance_required",
                )
            if self._repo.has_feedback(tx, event_id, principal.user_id):
                raise ConflictError(
                    "You have already submitted feedback for this event.",
                    code="feedback_already_submitted",
                )
            row = self._repo.create_feedback(
                tx,
                event_id=event_id,
                user_id=principal.user_id,
                rating=payload.rating,
                comment=payload.comment,
                created_at=now,
            )
            return self._to_feedback_item(row)

    def list_feedbacks(self, event_id: int) -> FeedbackListResponse:
        with transaction(self._store) as tx:
            event = self._repo.get_event(tx, event_id)
            if event is None:
                raise NotFoundError("Event not found.", code="event_not_found")
            rows = self._repo.list_feedbacks(tx, event_id)
            avg = round(sum(r.rating for r in rows) / len(rows), 2) if rows else None
            return FeedbackListResponse(
                event_id=event_id,
                total_count=len(rows),
                average_rating=avg,
                items=[self._to_feedback_item(r) for r in rows],
            )

    # ---- F12-B: Event Q&A (FR-65, FR-65.1) ----
    def create_inquiry(
        self,
        principal: Principal,
        event_id: int,
        payload: InquiryCreate,
    ) -> InquiryItem:
        with transaction(self._store) as tx:
            self._identity.require_active(tx, principal)
            event = self._repo.get_event(tx, event_id)
            if event is None:
                raise NotFoundError("Event not found.", code="event_not_found")
            if event.status != EventStatus.PUBLISHED:
                raise ConflictError(
                    "Inquiries are only allowed on Published events.",
                    code="event_not_published",
                )
            row = self._repo.create_inquiry(
                tx,
                event_id=event_id,
                asker_id=principal.user_id,
                question=payload.question,
                created_at=self._clock.now(),
            )
            return self._to_inquiry_item(row)

    def list_inquiries(self, event_id: int) -> InquiryListResponse:
        with transaction(self._store) as tx:
            event = self._repo.get_event(tx, event_id)
            if event is None:
                raise NotFoundError("Event not found.", code="event_not_found")
            rows = self._repo.list_inquiries(tx, event_id)
            return InquiryListResponse(
                event_id=event_id,
                total_count=len(rows),
                items=[self._to_inquiry_item(r) for r in rows],
            )

    def answer_inquiry(
        self,
        principal: Principal,
        inquiry_id: int,
        payload: InquiryAnswerRequest,
    ) -> InquiryItem:
        with transaction(self._store) as tx:
            inquiry = self._repo.get_inquiry_for_update(tx, inquiry_id)
            if inquiry is None:
                raise NotFoundError("Inquiry not found.", code="inquiry_not_found")
            event = self._repo.get_event(tx, inquiry.event_id)
            if event is None:
                raise NotFoundError("Event not found.", code="event_not_found")
            self._identity.require_owner(tx, principal, event.owner_id)
            now = self._clock.now()
            updated = self._repo.save_inquiry_answer(
                tx,
                inquiry_id=inquiry.id,
                answer=payload.answer,
                answered_by=principal.user_id,
                answered_at=now,
            )
            self._notifications.record_outcome(
                tx,
                outcome_key=f"inquiry_answer:{inquiry.id}",
                recipients=[inquiry.asker_id],
                notice=NoticeData(
                    kind=NoticeKind.N8,
                    event_id=event.id,
                    title=f"Organizer answered your question on {event.title}"[:120],
                    body=payload.answer[:2000],
                    created_at=now,
                ),
            )
            return self._to_inquiry_item(updated)

    @staticmethod
    def _to_feedback_item(row: FeedbackRow) -> FeedbackItem:
        return FeedbackItem(
            id=row.id,
            event_id=row.event_id,
            user_id=row.user_id,
            rating=row.rating,
            comment=row.comment,
            created_at=row.created_at,
        )

    @staticmethod
    def _to_inquiry_item(row: InquiryRow) -> InquiryItem:
        return InquiryItem(
            id=row.id,
            event_id=row.event_id,
            asker_id=row.asker_id,
            question=row.question,
            answer=row.answer,
            answered_by=row.answered_by,
            created_at=row.created_at,
            answered_at=row.answered_at,
        )
