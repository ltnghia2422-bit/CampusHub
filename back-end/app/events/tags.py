"""Tag catalog, seeding, proposal, and admin moderation logic (FR-52 / UC-09)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from app.events.schemas import (
    TagDecisionRequest,
    TagRequestCreate,
    TagRequestResponse,
    TagRequestStatus,
    TagResponse,
)

DEFAULT_TAGS: tuple[str, ...] = (
    "DRL",
    "Mandatory",
    "Business",
    "Study Abroad",
    "Scholarship",
    "Technology",
    "Workshop",
    "Seminar",
    "Club Activity",
    "Career",
)


def normalize_tag_name(name: str) -> str:
    """Normalize tag names matching PostgreSQL LOWER(BTRIM(name))."""
    return name.strip().lower()


class TagError(Exception):
    """Base domain error for tag operations."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class TagNotFoundError(TagError):
    """Raised when a tag or tag request does not exist."""

    def __init__(self, message: str = "Tag request not found.") -> None:
        super().__init__(message, status_code=404)


class TagConflictError(TagError):
    """Raised on duplicate normalized tag names or invalid state transitions."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=409)


class TagValidationError(TagError):
    """Raised on invalid tag input."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=422)


@dataclass(frozen=True)
class TagRecord:
    """Repository-level projection of an approved tag."""

    id: int
    name: str
    created_at: datetime


@dataclass(frozen=True)
class TagRequestRecord:
    """Repository-level projection of a tag proposal."""

    id: int
    proposer_id: int
    proposed_name: str
    status: TagRequestStatus
    submitted_at: datetime
    decided_by: int | None
    decision_note: str | None
    decided_at: datetime | None
    approved_tag_id: int | None


class ClockProtocol(Protocol):
    """Injectable server clock (PA3 / AGENTS.md §5)."""

    def now(self) -> datetime: ...


class PrincipalProtocol(Protocol):
    """Authenticated caller identity provided by auth module."""

    user_id: int


class IdentityGuardProtocol(Protocol):
    """Authorization checks delegated to IdentityService (auth module)."""

    def require_organizer(self, principal: PrincipalProtocol) -> None: ...

    def require_admin(self, principal: PrincipalProtocol) -> None: ...


class TagRepositoryProtocol(Protocol):
    """Persistence contract for tags and tag_requests tables."""

    def list_approved_tags(self) -> list[TagRecord]: ...

    def find_tag_by_normalized_name(self, normalized_name: str) -> TagRecord | None: ...

    def create_tag(self, name: str, created_at: datetime) -> TagRecord: ...

    def has_pending_request(
        self, proposer_id: int, normalized_name: str
    ) -> bool: ...

    def create_tag_request(
        self, proposer_id: int, proposed_name: str, submitted_at: datetime
    ) -> TagRequestRecord: ...

    def list_tag_requests(
        self, status: TagRequestStatus | None = None
    ) -> list[TagRequestRecord]: ...

    def get_tag_request_for_update(
        self, request_id: int
    ) -> TagRequestRecord | None: ...

    def update_tag_request_decision(
        self,
        request_id: int,
        *,
        status: TagRequestStatus,
        decided_by: int,
        decision_note: str,
        decided_at: datetime,
        approved_tag_id: int | None,
    ) -> TagRequestRecord: ...

    def commit(self) -> None: ...


class TagService:
    """Business logic for FR-52 tag catalog seeding, proposals, and admin review."""

    def __init__(
        self,
        repository: TagRepositoryProtocol,
        identity: IdentityGuardProtocol,
        clock: ClockProtocol,
    ) -> None:
        self._repo = repository
        self._identity = identity
        self._clock = clock

    def seed_default_tags(self) -> list[TagResponse]:
        """Idempotently seed the 10 default system tags."""
        now = self._clock.now()
        seeded: list[TagRecord] = []
        for tag_name in DEFAULT_TAGS:
            existing = self._repo.find_tag_by_normalized_name(
                normalize_tag_name(tag_name)
            )
            if existing is not None:
                seeded.append(existing)
                continue
            seeded.append(self._repo.create_tag(name=tag_name, created_at=now))
        self._repo.commit()
        return [TagResponse.model_validate(item) for item in seeded]

    def list_approved_tags(self) -> list[TagResponse]:
        """Return all approved tags sorted alphabetically by name."""
        records = self._repo.list_approved_tags()
        records_sorted = sorted(records, key=lambda r: r.name.lower())
        return [TagResponse.model_validate(item) for item in records_sorted]

    def request_tag(
        self, principal: PrincipalProtocol, payload: TagRequestCreate
    ) -> TagRequestResponse:
        """Allow an organizer to propose a new tag without attaching it immediately."""
        self._identity.require_organizer(principal)

        cleaned_name = payload.proposed_name.strip()
        if not cleaned_name:
            raise TagValidationError("Tag name must not be blank.")

        normalized = normalize_tag_name(cleaned_name)
        if self._repo.find_tag_by_normalized_name(normalized) is not None:
            raise TagConflictError("An approved tag with this name already exists.")

        if self._repo.has_pending_request(principal.user_id, normalized):
            raise TagConflictError(
                "You already have a pending proposal for this tag name."
            )

        record = self._repo.create_tag_request(
            proposer_id=principal.user_id,
            proposed_name=cleaned_name,
            submitted_at=self._clock.now(),
        )
        self._repo.commit()
        return TagRequestResponse.model_validate(record)

    def list_tag_requests(
        self,
        principal: PrincipalProtocol,
        status: TagRequestStatus | None = None,
    ) -> list[TagRequestResponse]:
        """List tag proposals for admin review, optionally filtered by status."""
        self._identity.require_admin(principal)
        records = self._repo.list_tag_requests(status=status)
        return [TagRequestResponse.model_validate(item) for item in records]

    def decide_tag(
        self,
        principal: PrincipalProtocol,
        request_id: int,
        payload: TagDecisionRequest,
    ) -> TagRequestResponse:
        """Approve or reject a pending tag proposal with a mandatory decision note."""
        self._identity.require_admin(principal)

        note = payload.decision_note.strip()
        if not note:
            raise TagValidationError("Decision note must not be blank.")

        request = self._repo.get_tag_request_for_update(request_id)
        if request is None:
            raise TagNotFoundError()

        if request.status != TagRequestStatus.PENDING:
            raise TagConflictError("Tag request has already been decided.")

        now = self._clock.now()
        approved_tag_id: int | None = None
        new_status = (
            TagRequestStatus.APPROVED
            if payload.approve
            else TagRequestStatus.REJECTED
        )

        if payload.approve:
            normalized = normalize_tag_name(request.proposed_name)
            if self._repo.find_tag_by_normalized_name(normalized) is not None:
                raise TagConflictError(
                    "An approved tag with this normalized name already exists."
                )
            created_tag = self._repo.create_tag(
                name=request.proposed_name.strip(),
                created_at=now,
            )
            approved_tag_id = created_tag.id

        updated = self._repo.update_tag_request_decision(
            request_id,
            status=new_status,
            decided_by=principal.user_id,
            decision_note=note,
            decided_at=now,
            approved_tag_id=approved_tag_id,
        )
        self._repo.commit()
        return TagRequestResponse.model_validate(updated)
