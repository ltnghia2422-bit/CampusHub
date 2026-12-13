"""Migration 0003 and its constraints on real PostgreSQL (PA3 §5.2.13-5.2.17, §5.3.2)."""

from typing import Any

import pytest
from alembic.config import Config
from sqlalchemy import Connection, Engine, insert, inspect
from support import START, add_event, add_user, assert_rejected

from alembic import command
from app.models import (
    Follow,
    Notification,
    NotificationMessage,
    Participation,
    ParticipationChange,
)

TABLES = {
    "participations",
    "participation_changes",
    "follows",
    "notification_messages",
    "notifications",
}


def participation_row(user: int, event: int, **values: Any) -> dict[str, Any]:
    return {
        "user_id": user,
        "event_id": event,
        "cycle_no": 1,
        "status": "Registered",
        "requested_at": START,
        "changed_at": START,
        **values,
    }


def add_participation(db: Connection) -> int:
    user = add_user(db)
    row = participation_row(user, add_event(db, user))
    statement = insert(Participation).values(**row).returning(Participation.id)
    return int(db.execute(statement).scalar_one())


def message_row(event: int | None, **values: Any) -> dict[str, Any]:
    return {
        "outcome_key": "k1",
        "kind": "N1",
        "event_id": event,
        "subject": "S",
        "body": "B",
        **values,
    }


def test_downgrade_removes_participation_tables_only(
    alembic_config: Config, engine: Engine
) -> None:
    command.downgrade(alembic_config, "0002")
    names = set(inspect(engine).get_table_names())
    assert not TABLES & names
    assert "events" in names

    command.upgrade(alembic_config, "head")
    assert set(inspect(engine).get_table_names()) >= TABLES


def test_indexes_of_pa3_exist(engine: Engine) -> None:
    with engine.connect() as connection:
        rows = connection.exec_driver_sql("SELECT indexname, indexdef FROM pg_indexes")
        indexes = {str(name): str(definition) for name, definition in rows}

    assert "PendingConfirmation" in indexes["ix_participations_pending_fifo"]
    assert "read_at IS NULL" in indexes["ix_notifications_unread"]
    assert "id DESC" in indexes["ix_notifications_recipient"]
    assert {"ix_participations_event_state", "ix_follows_organizer"} <= indexes.keys()


@pytest.mark.parametrize("status", ["Registered", "CancelledByUser", "PendingConfirmation"])
def test_one_participation_per_account_and_event(db: Connection, status: str) -> None:
    user = add_user(db)
    event = add_event(db, user)
    db.execute(insert(Participation).values(**participation_row(user, event)))

    assert_rejected(
        db,
        "uq_participations_user_id_event_id",
        insert(Participation).values(**participation_row(user, event, status=status)),
    )


@pytest.mark.parametrize(
    ("values", "constraint"),
    [({"cycle_no": 0}, "cycle_no_positive"), ({"status": "Waiting"}, "participations_status")],
)
def test_invalid_participation(db: Connection, values: dict[str, Any], constraint: str) -> None:
    user = add_user(db)
    row = participation_row(user, add_event(db, user), **values)

    assert_rejected(db, constraint, insert(Participation).values(**row))


def test_change_history_rules(db: Connection) -> None:
    row = {
        "participation_id": add_participation(db),
        "cycle_no": 1,
        "change_no": 1,
        "to_status": "Registered",
        "occurred_at": START,
    }
    db.execute(insert(ParticipationChange).values(**row))

    assert_rejected(
        db,
        "uq_participation_changes_participation_id_change_no",
        insert(ParticipationChange).values(**row),
    )
    for values, constraint in (
        ({"change_no": 2}, "first_change_only"),
        ({"change_no": 0, "from_status": "Registered"}, "change_no_positive"),
        ({"change_no": 2, "from_status": "Other"}, "from_status"),
        ({"change_no": 2, "from_status": "Registered", "to_status": "Other"}, "to_status"),
        ({"change_no": 2, "from_status": "Registered", "cycle_no": 0}, "cycle_no_positive"),
    ):
        assert_rejected(db, constraint, insert(ParticipationChange).values(**{**row, **values}))


def test_follow_pair_is_unique(db: Connection) -> None:
    follower = add_user(db)
    organizer = add_user(db, "b@example.com")
    statement = insert(Follow).values(follower_id=follower, organizer_id=organizer)
    db.execute(statement)

    assert_rejected(db, "pk_follows", statement)


@pytest.mark.parametrize(
    ("values", "constraint"),
    [
        ({"outcome_key": " "}, "outcome_key_nonblank"),
        ({"kind": "N10"}, "notification_messages_kind"),
        ({"subject": ""}, "subject_nonblank"),
        ({"body": "\n"}, "body_nonblank"),
        ({"event_id": None}, "event_reference"),
        ({"kind": "N9", "sender_id": "SENDER"}, "event_reference"),
        ({"kind": "N8"}, "notification_messages_sender"),
        ({"sender_id": "SENDER"}, "notification_messages_sender"),
        ({"kind": "N8", "sender_id": "SENDER", "subject": "s" * 121}, "custom_length"),
        ({"kind": "N8", "sender_id": "SENDER", "body": "b" * 2001}, "custom_length"),
    ],
)
def test_invalid_message(db: Connection, values: dict[str, Any], constraint: str) -> None:
    user = add_user(db)
    row = message_row(add_event(db, user), **values)
    if row.get("sender_id") == "SENDER":
        row["sender_id"] = user

    assert_rejected(db, constraint, insert(NotificationMessage).values(**row))


def test_custom_messages_at_the_length_limit(db: Connection) -> None:
    admin = add_user(db)
    row = message_row(None, kind="N9", sender_id=admin, subject="s" * 120, body="b" * 2000)

    db.execute(insert(NotificationMessage).values(**row))


def test_outcome_and_recipient_are_deduplicated(db: Connection) -> None:
    user = add_user(db)
    message = insert(NotificationMessage).values(**message_row(add_event(db, user)))
    message_id = db.execute(message.returning(NotificationMessage.id)).scalar_one()
    notice = insert(Notification).values(message_id=message_id, recipient_id=user)
    db.execute(notice)

    assert_rejected(db, "uq_notification_messages_outcome_key", message)
    assert_rejected(db, "uq_notifications_message_id_recipient_id", notice)
