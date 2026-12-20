"""Unit tests for F12-A (Event Feedback) and F12-B (Event Q&A)."""

from __future__ import annotations

from collections.abc import Collection
from datetime import UTC, datetime, timedelta
from typing import cast

import pytest
from pydantic import ValidationError

from app.auth.principal import Principal
from app.core.clock import FixedClock
from app.core.errors import ConflictError, ForbiddenError, NotFoundError
from app.core.store import Tx
from app.events.feedback_qa import (
    EventBrief,
    FeedbackQaService,
    FeedbackRow,
    InquiryRow,
)
from app.events.feedback_qa_schemas import (
    FeedbackCreate,
    InquiryAnswerRequest,
    InquiryCreate,
)
from app.models.events import EventStatus
from app.models.participation import NoticeKind
from app.notifications.service import NoticeData


class FakeStore:
    def __init__(self) -> None:
        self.commits = 0
        self.rollbacks = 0

    def begin(self) -> Tx:
        return cast(Tx, object())

    def commit(self, tx: Tx) -> None:
        self.commits += 1

    def rollback(self, tx: Tx) -> None:
        self.rollbacks += 1


class FakeIdentity:
    def __init__(self, owners: set[int] | None = None) -> None:
        self._owners = owners or set()

    def require_active(self, tx: Tx, principal: Principal) -> None:
        return None

    def require_owner(self, tx: Tx, principal: Principal, owner_id: int) -> None:
        if principal.user_id != owner_id or principal.user_id not in self._owners:
            raise ForbiddenError("Only the event owner may perform this action.")


class FakeNotifications:
    def __init__(self) -> None:
        self.recorded: list[tuple[str, list[int], NoticeData]] = []

    def record_outcome(
        self,
        tx: Tx,
        outcome_key: str,
        recipients: Collection[int],
        notice: NoticeData,
    ) -> None:
        self.recorded.append((outcome_key, list(recipients), notice))


class FakeFeedbackQaRepository:
    def __init__(self) -> None:
        self.events: dict[int, EventBrief] = {}
        self.attended: set[tuple[int, int]] = set()
        self.feedbacks: list[FeedbackRow] = []
        self.inquiries: list[InquiryRow] = []
        self._next_fb_id = 1
        self._next_inq_id = 1

    def get_event(self, tx: Tx, event_id: int) -> EventBrief | None:
        return self.events.get(event_id)

    def has_attended_participation(self, tx: Tx, event_id: int, user_id: int) -> bool:
        return (event_id, user_id) in self.attended

    def has_feedback(self, tx: Tx, event_id: int, user_id: int) -> bool:
        return any(f.event_id == event_id and f.user_id == user_id for f in self.feedbacks)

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
        row = FeedbackRow(
            id=self._next_fb_id,
            event_id=event_id,
            user_id=user_id,
            rating=rating,
            comment=comment,
            created_at=created_at,
        )
        self._next_fb_id += 1
        self.feedbacks.append(row)
        return row

    def list_feedbacks(self, tx: Tx, event_id: int) -> list[FeedbackRow]:
        return [f for f in reversed(self.feedbacks) if f.event_id == event_id]

    def create_inquiry(
        self,
        tx: Tx,
        *,
        event_id: int,
        asker_id: int,
        question: str,
        created_at: datetime,
    ) -> InquiryRow:
        row = InquiryRow(
            id=self._next_inq_id,
            event_id=event_id,
            asker_id=asker_id,
            question=question,
            answer=None,
            answered_by=None,
            created_at=created_at,
            answered_at=None,
        )
        self._next_inq_id += 1
        self.inquiries.append(row)
        return row

    def list_inquiries(self, tx: Tx, event_id: int) -> list[InquiryRow]:
        return [q for q in reversed(self.inquiries) if q.event_id == event_id]

    def get_inquiry_for_update(self, tx: Tx, inquiry_id: int) -> InquiryRow | None:
        return next((q for q in self.inquiries if q.id == inquiry_id), None)

    def save_inquiry_answer(
        self,
        tx: Tx,
        *,
        inquiry_id: int,
        answer: str,
        answered_by: int,
        answered_at: datetime,
    ) -> InquiryRow:
        for idx, q in enumerate(self.inquiries):
            if q.id == inquiry_id:
                updated = InquiryRow(
                    id=q.id,
                    event_id=q.event_id,
                    asker_id=q.asker_id,
                    question=q.question,
                    answer=answer,
                    answered_by=answered_by,
                    created_at=q.created_at,
                    answered_at=answered_at,
                )
                self.inquiries[idx] = updated
                return updated
        raise KeyError(inquiry_id)


def _principal(user_id: int) -> Principal:
    return Principal(
        user_id=user_id,
        token_id=f"tok-{user_id}",
        expires_at=datetime(2026, 12, 21, tzinfo=UTC),
    )


def _setup(
    now: datetime,
) -> tuple[FeedbackQaService, FakeFeedbackQaRepository, FakeNotifications, FakeStore]:
    store = FakeStore()
    repo = FakeFeedbackQaRepository()
    identity = FakeIdentity(owners={10})
    notifications = FakeNotifications()
    service = FeedbackQaService(
        store=store,
        repo=repo,
        identity=identity,
        notifications=notifications,
        clock=FixedClock(now),
    )
    return service, repo, notifications, store


# ---- F12-A: Event Feedback (FR-64, FR-64.1) ----
def test_feedback_submit_and_average_rating() -> None:
    now = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)
    service, repo, _, store = _setup(now)
    repo.events[1] = EventBrief(
        id=1,
        owner_id=10,
        title="AI Workshop",
        status=EventStatus.PUBLISHED,
        ends_at=now - timedelta(hours=1),
    )
    repo.attended.add((1, 20))
    repo.attended.add((1, 21))

    fb1 = service.submit_feedback(_principal(20), 1, FeedbackCreate(rating=5, comment="Great!"))
    fb2 = service.submit_feedback(_principal(21), 1, FeedbackCreate(rating=4, comment="Good"))

    assert fb1.rating == 5
    assert fb2.rating == 4
    listing = service.list_feedbacks(1)
    assert listing.total_count == 2
    assert listing.average_rating == 4.5
    assert store.commits == 3


def test_feedback_rejects_unattended_with_403() -> None:
    now = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)
    service, repo, _, _ = _setup(now)
    repo.events[1] = EventBrief(
        id=1,
        owner_id=10,
        title="AI Workshop",
        status=EventStatus.PUBLISHED,
        ends_at=now - timedelta(hours=1),
    )

    with pytest.raises(ForbiddenError) as exc_info:
        service.submit_feedback(_principal(20), 1, FeedbackCreate(rating=5, comment="Nice"))
    assert exc_info.value.code == "attendance_required"


def test_feedback_rejects_before_event_ends_with_409() -> None:
    now = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)
    service, repo, _, _ = _setup(now)
    repo.events[1] = EventBrief(
        id=1,
        owner_id=10,
        title="AI Workshop",
        status=EventStatus.PUBLISHED,
        ends_at=now + timedelta(minutes=30),
    )
    repo.attended.add((1, 20))

    with pytest.raises(ConflictError) as exc_info:
        service.submit_feedback(_principal(20), 1, FeedbackCreate(rating=4))
    assert exc_info.value.code == "event_not_ended"


def test_feedback_rejects_duplicate_submission_with_409() -> None:
    now = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)
    service, repo, _, _ = _setup(now)
    repo.events[1] = EventBrief(
        id=1,
        owner_id=10,
        title="AI Workshop",
        status=EventStatus.PUBLISHED,
        ends_at=now - timedelta(hours=2),
    )
    repo.attended.add((1, 20))

    service.submit_feedback(_principal(20), 1, FeedbackCreate(rating=5))
    with pytest.raises(ConflictError) as exc_info:
        service.submit_feedback(_principal(20), 1, FeedbackCreate(rating=3))
    assert exc_info.value.code == "feedback_already_submitted"


def test_feedback_rejects_invalid_rating() -> None:
    with pytest.raises(ValidationError):
        FeedbackCreate(rating=0)
    with pytest.raises(ValidationError):
        FeedbackCreate(rating=6)


# ---- F12-B: Event Q&A (FR-65, FR-65.1, NFR-07) ----
def test_inquiry_sanitizes_xss_and_owner_answer_triggers_notification() -> None:
    now = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)
    service, repo, notifications, _ = _setup(now)
    repo.events[1] = EventBrief(
        id=1,
        owner_id=10,
        title="AI Workshop",
        status=EventStatus.PUBLISHED,
        ends_at=now + timedelta(days=2),
    )

    inq = service.create_inquiry(
        _principal(20),
        1,
        InquiryCreate(question="  <script>alert('xss')</script> Is food provided?  "),
    )
    assert "<script>" not in inq.question
    assert "&lt;script&gt;" in inq.question

    answered = service.answer_inquiry(
        _principal(10),
        inq.id,
        InquiryAnswerRequest(answer="Yes, <b>snacks</b> are provided!"),
    )
    assert answered.answered_by == 10
    assert answered.answered_at == now
    assert "<b>" not in (answered.answer or "")
    assert "&lt;b&gt;" in (answered.answer or "")

    assert len(notifications.recorded) == 1
    key, recipients, notice = notifications.recorded[0]
    assert key == f"inquiry_answer:{inq.id}"
    assert recipients == [20]
    assert notice.kind == NoticeKind.N8
    assert notice.event_id == 1


def test_inquiry_answer_rejects_non_owner_with_403() -> None:
    now = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)
    service, repo, notifications, _ = _setup(now)
    repo.events[1] = EventBrief(
        id=1,
        owner_id=10,
        title="AI Workshop",
        status=EventStatus.PUBLISHED,
        ends_at=now + timedelta(days=2),
    )
    inq = service.create_inquiry(_principal(20), 1, InquiryCreate(question="Where is room B101?"))

    with pytest.raises(ForbiddenError):
        service.answer_inquiry(
            _principal(99),
            inq.id,
            InquiryAnswerRequest(answer="Unauthorized answer"),
        )
    assert notifications.recorded == []


def test_inquiry_missing_event_returns_404() -> None:
    now = datetime(2026, 12, 20, 12, 0, tzinfo=UTC)
    service, _, _, _ = _setup(now)
    with pytest.raises(NotFoundError):
        service.list_inquiries(999)
