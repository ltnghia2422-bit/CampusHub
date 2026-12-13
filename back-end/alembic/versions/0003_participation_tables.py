"""Participation, follow and notification tables (PA3 §5.2.13-5.2.17, indexes from §5.3.2).

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-05
"""

import sqlalchemy as sa

from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | None = None
depends_on: str | None = None

STATUSES = (
    "'PendingConfirmation', 'Registered', 'RejectedFull', 'CancelledByUser', 'CancelledByOrganizer'"
)
KINDS = "'N1', 'N2', 'N3', 'N4', 'N5', 'N6', 'N7', 'N8', 'N9', 'PendingFullFailure'"
CUSTOM = "kind IN ('N8', 'N9')"


def _id() -> sa.Column[int]:
    return sa.Column("id", sa.BigInteger, sa.Identity(), nullable=False)


def _text(name: str, nullable: bool = False) -> sa.Column[str]:
    return sa.Column(name, sa.Text, nullable=nullable)


def _bigint(name: str, nullable: bool = False) -> sa.Column[int]:
    return sa.Column(name, sa.BigInteger, nullable=nullable)


def _integer(name: str) -> sa.Column[int]:
    return sa.Column(name, sa.Integer, nullable=False)


def _instant(name: str, nullable: bool = False) -> sa.Column[sa.DateTime]:
    return sa.Column(name, sa.DateTime(timezone=True), nullable=nullable)


def _created() -> sa.Column[sa.DateTime]:
    return sa.Column(
        "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
    )


def _fk(table: str, column: str, target: str) -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint([column], [f"{target}.id"], name=f"fk_{table}_{column}")


def _check(table: str, name: str, condition: str) -> sa.CheckConstraint:
    return sa.CheckConstraint(condition, name=op.f(f"ck_{table}_{name}"))


def _nonblank(column: str) -> str:
    return rf"{column} ~ '\S'"


def _create_participations() -> None:
    table = "participations"
    op.create_table(
        table,
        _id(),
        _bigint("user_id"),
        _bigint("event_id"),
        _integer("cycle_no"),
        _text("status"),
        _instant("requested_at"),
        _instant("changed_at"),
        sa.PrimaryKeyConstraint("id", name="pk_participations"),
        sa.UniqueConstraint("user_id", "event_id", name="uq_participations_user_id_event_id"),
        _fk(table, "user_id", "users"),
        _fk(table, "event_id", "events"),
        _check(table, "cycle_no_positive", "cycle_no >= 1"),
        _check(table, "status", f"status IN ({STATUSES})"),
    )
    op.create_index("ix_participations_event_state", table, ["event_id", "status", "id"])
    op.create_index(
        "ix_participations_pending_fifo",
        table,
        ["event_id", "requested_at", "id"],
        postgresql_where=sa.text("status = 'PendingConfirmation'"),
    )


def _create_participation_changes() -> None:
    table = "participation_changes"
    op.create_table(
        table,
        _id(),
        _bigint("participation_id"),
        _integer("cycle_no"),
        _integer("change_no"),
        _text("from_status", nullable=True),
        _text("to_status"),
        _instant("occurred_at"),
        sa.PrimaryKeyConstraint("id", name="pk_participation_changes"),
        sa.UniqueConstraint(
            "participation_id",
            "change_no",
            name="uq_participation_changes_participation_id_change_no",
        ),
        _fk(table, "participation_id", "participations"),
        _check(table, "cycle_no_positive", "cycle_no >= 1"),
        _check(table, "change_no_positive", "change_no >= 1"),
        _check(table, "from_status", f"from_status IS NULL OR from_status IN ({STATUSES})"),
        _check(table, "to_status", f"to_status IN ({STATUSES})"),
        # Interpretation of PA3 §5.2.14 ("NULL only for the first stored acceptance"):
        # the first stored change is change_no = 1 (change_no runs across cycles).
        _check(table, "first_change_only", "from_status IS NOT NULL OR change_no = 1"),
    )


def _create_follows() -> None:
    table = "follows"
    op.create_table(
        table,
        _bigint("follower_id"),
        _bigint("organizer_id"),
        _created(),
        sa.PrimaryKeyConstraint("follower_id", "organizer_id", name="pk_follows"),
        _fk(table, "follower_id", "users"),
        _fk(table, "organizer_id", "users"),
    )
    op.create_index("ix_follows_organizer", table, ["organizer_id", "follower_id"])


def _create_notification_messages() -> None:
    table = "notification_messages"
    op.create_table(
        table,
        _id(),
        _text("outcome_key"),
        _text("kind"),
        _bigint("event_id", nullable=True),
        _bigint("sender_id", nullable=True),
        _text("subject"),
        _text("body"),
        _created(),
        sa.PrimaryKeyConstraint("id", name="pk_notification_messages"),
        sa.UniqueConstraint("outcome_key", name="uq_notification_messages_outcome_key"),
        _fk(table, "event_id", "events"),
        _fk(table, "sender_id", "users"),
        _check(table, "outcome_key_nonblank", _nonblank("outcome_key")),
        _check(table, "kind", f"kind IN ({KINDS})"),
        _check(table, "subject_nonblank", _nonblank("subject")),
        _check(table, "body_nonblank", _nonblank("body")),
        _check(
            table,
            "custom_length",
            f"NOT ({CUSTOM}) OR (char_length(subject) <= 120 AND char_length(body) <= 2000)",
        ),
        _check(table, "event_reference", "(kind = 'N9') = (event_id IS NULL)"),
        _check(table, "sender", f"({CUSTOM}) = (sender_id IS NOT NULL)"),
    )


def _create_notifications() -> None:
    table = "notifications"
    op.create_table(
        table,
        _id(),
        _bigint("message_id"),
        _bigint("recipient_id"),
        _instant("read_at", nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_notifications"),
        sa.UniqueConstraint(
            "message_id", "recipient_id", name="uq_notifications_message_id_recipient_id"
        ),
        _fk(table, "message_id", "notification_messages"),
        _fk(table, "recipient_id", "users"),
    )
    op.create_index("ix_notifications_recipient", table, ["recipient_id", sa.text("id DESC")])
    op.create_index(
        "ix_notifications_unread",
        table,
        ["recipient_id", "id"],
        postgresql_where=sa.text("read_at IS NULL"),
    )


def upgrade() -> None:
    _create_participations()
    _create_participation_changes()
    _create_follows()
    _create_notification_messages()
    _create_notifications()


def downgrade() -> None:
    # Indexes are dropped together with their tables.
    for table in (
        "notifications",
        "notification_messages",
        "follows",
        "participation_changes",
        "participations",
    ):
        op.drop_table(table)
