"""Unit tests for TagService (FR-52 / UC-09) covering TC-TAG, TC-ADM, TC-SRC."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta

import pytest

from app.core.clock import FixedClock
from app.events.schemas import (
    TagCreate,
    TagDecisionRequest,
    TagRequestCreate,
    TagRequestStatus,
    TagSortBy,
    TagUpdate,
)
from app.events.tags import (
    DEFAULT_TAGS,
    TagConflictError,
    TagError,
    TagNotFoundError,
    TagRecord,
    TagRequestRecord,
    TagService,
    normalize_tag_name,
)

BASE_NOW = datetime(2026, 12, 15, 10, 0, tzinfo=UTC)


@dataclass
class FakePrincipal:
    user_id: int
    organizer: bool = False
    admin: bool = False


class FakeIdentityGuard:
    def require_organizer(self, principal: FakePrincipal) -> None:
        if not (principal.organizer or principal.admin):
            raise TagError("Organizer privilege required.", status_code=403, code="forbidden")

    def require_admin(self, principal: FakePrincipal) -> None:
        if not principal.admin:
            raise TagError("Admin privilege required.", status_code=403, code="forbidden")


class FakeTagNotifications:
    def __init__(self) -> None:
        self.sent: list[dict[str, object]] = []

    def record_tag_notification(
        self,
        *,
        idempotency_key: str,
        recipient_user_ids: list[int],
        kind: str,
        tag_request_id: int,
        message: str,
    ) -> None:
        self.sent.append(
            {
                "key": idempotency_key,
                "recipients": list(recipient_user_ids),
                "kind": kind,
                "tag_request_id": tag_request_id,
                "message": message,
            }
        )


class FakeTagRepository:
    def __init__(self) -> None:
        self.tags: dict[int, TagRecord] = {}
        self.requests: dict[int, TagRequestRecord] = {}
        self.admin_ids: list[int] = [1, 2]
        self._next_tag_id = 1
        self._next_req_id = 1
        self.committed = 0

    def list_approved_tags(self) -> list[TagRecord]:
        return list(self.tags.values())

    def get_tag_by_id(self, tag_id: int) -> TagRecord | None:
        return self.tags.get(tag_id)

    def find_tag_by_normalized_name(self, normalized_name: str) -> TagRecord | None:
        for tag in self.tags.values():
            if normalize_tag_name(tag.name) == normalized_name:
                return tag
        return None

    def create_tag(self, name: str, created_at: datetime) -> TagRecord:
        tid = self._next_tag_id
        self._next_tag_id += 1
        rec = TagRecord(id=tid, name=name, created_at=created_at)
        self.tags[tid] = rec
        return rec

    def update_tag(self, tag_id: int, *, name: str) -> TagRecord:
        updated = replace(self.tags[tag_id], name=name)
        self.tags[tag_id] = updated
        return updated

    def delete_tag(self, tag_id: int) -> None:
        self.tags.pop(tag_id, None)

    def list_admin_user_ids(self) -> list[int]:
        return list(self.admin_ids)

    def has_pending_request(self, proposer_id: int, normalized_name: str) -> bool:
        return any(
            r.proposer_id == proposer_id
            and r.status == TagRequestStatus.PENDING
            and normalize_tag_name(r.proposed_name) == normalized_name
            for r in self.requests.values()
        )

    def create_tag_request(
        self, proposer_id: int, proposed_name: str, submitted_at: datetime
    ) -> TagRequestRecord:
        rid = self._next_req_id
        self._next_req_id += 1
        rec = TagRequestRecord(
            id=rid,
            proposer_id=proposer_id,
            proposed_name=proposed_name,
            status=TagRequestStatus.PENDING,
            submitted_at=submitted_at,
            decided_by=None,
            decision_note=None,
            decided_at=None,
            approved_tag_id=None,
        )
        self.requests[rid] = rec
        return rec

    def list_tag_requests(self, status: TagRequestStatus | None = None) -> list[TagRequestRecord]:
        return [r for r in self.requests.values() if status is None or r.status == status]

    def get_tag_request_for_update(self, request_id: int) -> TagRequestRecord | None:
        return self.requests.get(request_id)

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
        updated = replace(
            self.requests[request_id],
            status=status,
            decided_by=decided_by,
            decision_note=decision_note,
            decided_at=decided_at,
            approved_tag_id=approved_tag_id,
        )
        self.requests[request_id] = updated
        return updated

    def commit(self) -> None:
        self.committed += 1


def _make_service() -> tuple[TagService, FakeTagRepository, FakeTagNotifications]:
    repo = FakeTagRepository()
    notif = FakeTagNotifications()
    svc = TagService(repo, FakeIdentityGuard(), FixedClock(BASE_NOW), notif)
    return svc, repo, notif


def test_seed_default_tags_is_idempotent() -> None:
    svc, _, _ = _make_service()
    first = svc.seed_default_tags()
    second = svc.seed_default_tags()
    assert len(first) == len(DEFAULT_TAGS) == 10
    assert [t.name for t in first] == [t.name for t in second]


def test_organizer_tag_request_flow_and_duplicates() -> None:
    svc, _, notif = _make_service()
    svc.seed_default_tags()
    org = FakePrincipal(user_id=20, organizer=True)
    student = FakePrincipal(user_id=30)

    # TC-TAG-01: valid proposal notifies admins
    req = svc.request_tag(org, TagRequestCreate(proposed_name="AI Robotics"))
    assert req.status == TagRequestStatus.PENDING
    assert len(notif.sent) == 1
    assert notif.sent[0]["kind"] == "TagRequestSubmitted"
    assert notif.sent[0]["recipients"] == [1, 2]

    # TC-TAG-02: duplicate of existing approved tag (case/whitespace insensitive)
    with pytest.raises(TagConflictError):
        svc.request_tag(org, TagRequestCreate(proposed_name="  drl  "))

    # TC-TAG-03: duplicate pending request from same organizer
    with pytest.raises(TagConflictError):
        svc.request_tag(org, TagRequestCreate(proposed_name="ai robotics"))

    # TC-TAG-05: non-organizer forbidden
    with pytest.raises(TagError) as exc_info:
        svc.request_tag(student, TagRequestCreate(proposed_name="Music"))
    assert exc_info.value.status_code == 403


def test_admin_decide_approve_and_deny() -> None:
    svc, _, notif = _make_service()
    org = FakePrincipal(user_id=20, organizer=True)
    admin = FakePrincipal(user_id=1, admin=True)

    # TC-ADM-01: Approve
    req1 = svc.request_tag(org, TagRequestCreate(proposed_name="AI Robotics"))
    decided1 = svc.decide_tag(
        admin,
        req1.id,
        TagDecisionRequest(approve=True, decision_note="Looks great"),
    )
    assert decided1.status == TagRequestStatus.APPROVED
    assert decided1.approved_tag_id is not None
    assert any(t.name == "AI Robotics" for t in svc.list_approved_tags())
    assert notif.sent[-1]["kind"] == "TagRequestDecided"

    # TC-ADM-02: Deny
    req2 = svc.request_tag(org, TagRequestCreate(proposed_name="Spam Tag"))
    decided2 = svc.decide_tag(
        admin,
        req2.id,
        TagDecisionRequest(approve=False, decision_note="Not relevant"),
    )
    assert decided2.status == TagRequestStatus.REJECTED
    assert decided2.approved_tag_id is None


def test_admin_crud_and_search_sort_tags() -> None:
    svc, repo, _ = _make_service()
    admin = FakePrincipal(user_id=1, admin=True)
    student = FakePrincipal(user_id=30)

    # TC-ADM-04: Admin create
    created = svc.create_tag(admin, TagCreate(name="Hackathon"))
    assert created.name == "Hackathon"

    # TC-ADM-05: Admin rename
    updated = svc.update_tag(admin, created.id, TagUpdate(name="AI Hackathon"))
    assert updated.name == "AI Hackathon"

    # TC-ADM-06: Rename conflict
    other = svc.create_tag(admin, TagCreate(name="Workshop"))
    with pytest.raises(TagConflictError):
        svc.update_tag(admin, other.id, TagUpdate(name="ai hackathon"))

    # TC-SRC-05: Search with # and sort
    repo.tags[other.id] = replace(repo.tags[other.id], created_at=BASE_NOW + timedelta(minutes=5))
    found = svc.list_approved_tags(q="#work", sort_by=TagSortBy.NAME_DESC)
    assert [t.name for t in found] == ["Workshop"]

    # TC-ADM-07: Delete
    svc.delete_tag(admin, created.id)
    with pytest.raises(TagNotFoundError):
        svc.delete_tag(admin, created.id)

    # TC-ADM-08: Non-admin forbidden
    with pytest.raises(TagError) as exc_info:
        svc.create_tag(student, TagCreate(name="Forbidden"))
    assert exc_info.value.status_code == 403
