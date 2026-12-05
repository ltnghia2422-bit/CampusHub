"""Migration 0002 and its constraints on real PostgreSQL (PA3 §5.2.7-5.2.12, §5.3.2)."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from alembic.config import Config
from sqlalchemy import Connection, Engine, insert, inspect
from support import add_event, add_user, assert_rejected, before_start, event_row

from alembic import command
from app.models import Event, EventReview, EventTag, ReviewTag, Tag, TagRequest

TABLES = {"tags", "tag_requests", "events", "event_tags", "event_reviews", "review_tags"}
START = event_row(0)["starts_at"]
NOW = datetime(2026, 1, 1, tzinfo=UTC)


def review_row(event: int, **values: Any) -> dict[str, Any]:
    return {
        "event_id": event,
        "kind": "PublishedRevision",
        "base_event_version": 1,
        "proposed_title": "T",
        "proposed_description": "D",
        "proposed_location": "L",
        "proposed_starts_at": START,
        "proposed_ends_at": START + timedelta(hours=2),
        "proposed_capacity": 10,
        "proposed_cutoff_at": before_start(72),
        **values,
    }


def add_tag(db: Connection, name: str = "DRL") -> int:
    return int(db.execute(insert(Tag).values(name=name).returning(Tag.id)).scalar_one())


def test_downgrade_removes_event_tables_only(alembic_config: Config, engine: Engine) -> None:
    command.downgrade(alembic_config, "0001")
    names = set(inspect(engine).get_table_names())
    assert not TABLES & names
    assert "users" in names

    command.upgrade(alembic_config, "head")
    assert set(inspect(engine).get_table_names()) >= TABLES


def test_indexes_of_pa3_exist(engine: Engine) -> None:
    with engine.connect() as connection:
        names = set(connection.exec_driver_sql("SELECT indexname FROM pg_indexes").scalars())

    assert {
        "uq_tags_normalized_name",
        "uq_event_reviews_open",
        "ix_events_public_start",
        "ix_events_owner",
        "ix_event_tags_tag",
        "ix_event_reviews_queue",
    } <= names


@pytest.mark.parametrize("duplicate", ["drl", " DRL ", "Drl"])
def test_tag_name_is_unique_after_normalization(db: Connection, duplicate: str) -> None:
    add_tag(db)

    assert_rejected(db, "uq_tags_normalized_name", insert(Tag).values(name=duplicate))


def test_blank_tag_is_rejected(db: Connection) -> None:
    assert_rejected(db, "name_nonblank", insert(Tag).values(name=" \t"))


def test_duplicate_pending_proposal_from_same_account(db: Connection) -> None:
    first = add_user(db)
    other = add_user(db, "b@example.com")
    db.execute(insert(TagRequest).values(proposer_id=first, proposed_name="Chess"))
    db.execute(insert(TagRequest).values(proposer_id=other, proposed_name="Chess"))

    assert_rejected(
        db,
        "uq_tag_requests_pending",
        insert(TagRequest).values(proposer_id=first, proposed_name=" chess "),
    )


@pytest.mark.parametrize(
    ("values", "constraint"),
    [
        ({"proposed_name": " "}, "proposed_name_nonblank"),
        ({"status": "Approved"}, "decision_complete"),
        ({"decision_note": "early"}, "decision_complete"),
    ],
)
def test_invalid_tag_request(db: Connection, values: dict[str, Any], constraint: str) -> None:
    row = {"proposer_id": add_user(db), "proposed_name": "Chess", **values}

    assert_rejected(db, constraint, insert(TagRequest).values(**row))


def test_only_approved_request_names_a_tag(db: Connection) -> None:
    row = {"proposer_id": add_user(db), "proposed_name": "Chess", "approved_tag_id": add_tag(db)}

    assert_rejected(db, "approved_tag_only_if_approved", insert(TagRequest).values(**row))


@pytest.mark.parametrize("hours", [24, 72, 168])
def test_cutoff_boundaries_are_accepted(db: Connection, hours: int) -> None:
    owner = add_user(db)

    db.execute(insert(Event).values(**event_row(owner, cutoff_at=before_start(hours))))


@pytest.mark.parametrize(
    ("values", "constraint"),
    [
        ({"cutoff_at": before_start(23.99)}, "cutoff_window"),
        ({"cutoff_at": before_start(168.01)}, "cutoff_window"),
        ({"ends_at": START}, "ends_after_start"),
        ({"capacity": 0}, "capacity_positive"),
        ({"title": " "}, "title_nonblank"),
        ({"description": ""}, "description_nonblank"),
        ({"location": "\n"}, "location_nonblank"),
        ({"image_url": ""}, "image_url_nonblank"),
        ({"status": "Archived"}, "ck_events_status"),
        ({"version": 0}, "version_positive"),
        ({"status": "Cancelled"}, "cancellation_complete"),
        ({"status": "Cancelled", "cancelled_at": NOW}, "cancellation_complete"),
        ({"cancellation_reason": "why"}, "cancellation_complete"),
    ],
)
def test_invalid_event(db: Connection, values: dict[str, Any], constraint: str) -> None:
    row = event_row(add_user(db), **values)

    assert_rejected(db, constraint, insert(Event).values(**row))


@pytest.mark.parametrize(
    ("values", "constraint"),
    [
        ({"kind": "Other"}, "ck_event_reviews_kind"),
        ({"status": "Open"}, "ck_event_reviews"),
        ({"base_event_version": 0}, "base_event_version_positive"),
        ({"proposed_capacity": 0}, "proposed_capacity_positive"),
        ({"proposed_title": ""}, "proposed_title_nonblank"),
        ({"proposed_ends_at": START}, "ends_after_start"),
        ({"proposed_cutoff_at": before_start(1)}, "cutoff_window"),
        ({"status": "Approved"}, "decision_complete"),
        ({"decision_note": "early"}, "decision_complete"),
        ({"kind": "InitialSubmission", "invalidated_at": NOW}, "invalidation_scope"),
    ],
)
def test_invalid_review(db: Connection, values: dict[str, Any], constraint: str) -> None:
    row = review_row(add_event(db, add_user(db)), **values)

    assert_rejected(db, constraint, insert(EventReview).values(**row))


def test_one_open_review_per_event(db: Connection) -> None:
    owner = add_user(db)
    event = add_event(db, owner)
    decided = {"reviewer_id": owner, "decision_note": "no", "decided_at": NOW}
    db.execute(insert(EventReview).values(**review_row(event, status="Rejected", **decided)))
    db.execute(insert(EventReview).values(**review_row(event, invalidated_at=NOW)))
    db.execute(insert(EventReview).values(**review_row(event, status="InReview")))

    assert_rejected(db, "uq_event_reviews_open", insert(EventReview).values(**review_row(event)))


def test_tag_links_are_unique_and_referential(db: Connection) -> None:
    event = add_event(db, add_user(db))
    tag = add_tag(db)
    statement = insert(EventReview).values(**review_row(event)).returning(EventReview.id)
    review = db.execute(statement).scalar_one()
    event_link = insert(EventTag).values(event_id=event, tag_id=tag)
    review_link = insert(ReviewTag).values(review_id=review, tag_id=tag)
    db.execute(event_link)
    db.execute(review_link)

    assert_rejected(db, "pk_event_tags", event_link)
    assert_rejected(db, "pk_review_tags", review_link)
    assert_rejected(db, "fk_event_tags_tag_id", insert(EventTag).values(event_id=event, tag_id=-1))
