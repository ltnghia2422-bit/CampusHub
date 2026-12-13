"""Helpers shared by the schema tests."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from sqlalchemy import Connection, insert
from sqlalchemy.exc import IntegrityError

from app.models import Event, User


def add_user(db: Connection, email: str = "a@example.com", **values: Any) -> int:
    row = {"email": email, "full_name": "A", "password_hash": "hash", **values}
    return int(db.execute(insert(User).values(**row).returning(User.id)).scalar_one())


def assert_rejected(db: Connection, constraint: str, statement: Any) -> None:
    savepoint = db.begin_nested()
    with pytest.raises(IntegrityError) as caught:
        db.execute(statement)
    savepoint.rollback()
    assert constraint in str(caught.value.orig)


START = datetime(2026, 6, 1, 9, 0, tzinfo=UTC)


def before_start(hours: float) -> datetime:
    return START - timedelta(hours=hours)


def event_row(owner: int, **values: Any) -> dict[str, Any]:
    return {
        "owner_id": owner,
        "title": "T",
        "description": "D",
        "location": "L",
        "starts_at": START,
        "ends_at": START + timedelta(hours=2),
        "capacity": 10,
        "cutoff_at": before_start(72),
        **values,
    }


def add_event(db: Connection, owner: int) -> int:
    statement = insert(Event).values(**event_row(owner)).returning(Event.id)
    return int(db.execute(statement).scalar_one())
