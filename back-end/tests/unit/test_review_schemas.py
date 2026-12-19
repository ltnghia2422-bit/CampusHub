"""Unit tests for F07 admin review Pydantic schemas (CH-301..302)."""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from app.events.review_schemas import ReviewDecisionRequest, ReviewDecisionResponse
from app.models.events import EventStatus, ReviewKind, ReviewStatus


def test_review_decision_request_trims_note_and_enforces_strict_fields() -> None:
    req = ReviewDecisionRequest.model_validate(
        {"expectedVersion": 1, "approve": True, "note": "  Looks good  "}
    )
    assert req.expected_version == 1
    assert req.approve is True
    assert req.note == "Looks good"

    for bad_payload in (
        {"expectedVersion": 1, "approve": True, "note": "   "},
        {"expectedVersion": 1, "approve": False, "note": ""},
        {"expectedVersion": 0, "approve": True, "note": "ok"},
        {"expectedVersion": "1", "approve": True, "note": "ok"},
        {"expectedVersion": 1, "approve": "true", "note": "ok"},
        {"expectedVersion": 1, "approve": True, "note": "ok", "extra": 1},
    ):
        with pytest.raises(ValidationError):
            ReviewDecisionRequest.model_validate(bad_payload)


def test_review_decision_response_serializes_camel_case_and_ho_chi_minh_timezone() -> None:
    decided = datetime(2026, 6, 1, 2, 0, tzinfo=UTC)
    resp = ReviewDecisionResponse.of(
        review_id=5,
        event_id=12,
        kind=ReviewKind.INITIAL_SUBMISSION,
        review_status=ReviewStatus.APPROVED,
        review_version=2,
        event_status=EventStatus.PUBLISHED,
        event_version=2,
        decision_note="Approved",
        decided_at=decided,
    )
    dumped = resp.model_dump(by_alias=True, mode="json")
    assert dumped["reviewId"] == 5
    assert dumped["eventId"] == 12
    assert dumped["kind"] == "InitialSubmission"
    assert dumped["reviewStatus"] == "Approved"
    assert dumped["reviewVersion"] == 2
    assert dumped["eventStatus"] == "Published"
    assert dumped["eventVersion"] == 2
    assert dumped["decisionNote"] == "Approved"
    assert dumped["decidedAt"].endswith("+07:00")
