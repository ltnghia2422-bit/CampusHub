"""PA4 event state conflicts on organizer writes."""

from datetime import timedelta

import pytest
from identity_support import account
from sqlalchemy import select
from support import START, before_start
from test_admin_reviews import _bearer, _make_client, _seed_event
from test_notifications_api import _seed_participation

from app.core.clock import FixedClock
from app.models.events import Event, EventReview, EventStatus
from app.models.participation import ParticipationStatus


def snapshot(engine, eid):
    with engine.connect() as conn:
        event = conn.execute(select(Event.__table__).where(Event.id == eid)).one()
        reviews = conn.execute(
            select(EventReview.__table__).where(EventReview.event_id == eid)
        ).all()
        return event, reviews


@pytest.mark.parametrize("seconds", [-1, 0, 1])
def test_TC_16_submit_cutoff_boundary(engine, seconds):
    owner = account(engine, organizer_enabled=True)
    cutoff = before_start(24)
    eid = _seed_event(engine, owner, status=EventStatus.DRAFT, cutoff_at=cutoff)
    before = snapshot(engine, eid)
    client, _, tokens = _make_client(engine, FixedClock(cutoff + timedelta(seconds=seconds)))
    with client:
        res = client.post(
            f"/api/organizer/events/{eid}/submit",
            headers=_bearer(tokens.issue(owner).token),
            json={"expected_version": 1},
        )
    if seconds < 0:
        assert res.is_success
        assert len(snapshot(engine, eid)[1]) == 1
    else:
        assert snapshot(engine, eid) == before
        assert res.status_code == 409


@pytest.mark.parametrize("capacity", [0, 1, 2, 3])
def test_TC_72_capacity_at_registered_boundary(engine, capacity):
    owner = account(engine, organizer_enabled=True)
    eid = _seed_event(engine, owner, status=EventStatus.PUBLISHED)
    for _ in range(2):
        _seed_participation(
            engine,
            user_id=account(engine, student=True),
            event_id=eid,
            status=ParticipationStatus.REGISTERED,
        )
    before = snapshot(engine, eid)
    client, _, tokens = _make_client(engine, FixedClock(before_start(96)))
    with client:
        res = client.put(
            f"/api/organizer/events/{eid}",
            headers=_bearer(tokens.issue(owner).token),
            json=dict(
                title="Revision",
                description="Details",
                location="Room A",
                starts_at=START.isoformat(),
                ends_at=(START + timedelta(hours=2)).isoformat(),
                capacity=capacity,
                expected_version=1,
            ),
        )
    if capacity < 2:
        assert snapshot(engine, eid) == before
        assert res.status_code == (422 if capacity == 0 else 409)
    else:
        assert res.is_success
        (review,) = snapshot(engine, eid)[1]
        assert review.proposed_capacity == capacity
