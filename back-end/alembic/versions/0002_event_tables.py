"""Tag, event and review tables (PA3 §5.2.7-5.2.12, indexes from §5.3.2).

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-05
"""

import sqlalchemy as sa

from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | None = None
depends_on: str | None = None

OPEN_REVIEW = "'PendingReview', 'InReview'"
OPEN_REVIEW_ROW = f"status IN ({OPEN_REVIEW}) AND invalidated_at IS NULL"


def _id() -> sa.Column[int]:
    return sa.Column("id", sa.BigInteger, sa.Identity(), nullable=False)


def _text(name: str, nullable: bool = False) -> sa.Column[str]:
    return sa.Column(name, sa.Text, nullable=nullable)


def _bigint(name: str, nullable: bool = False) -> sa.Column[int]:
    return sa.Column(name, sa.BigInteger, nullable=nullable)


def _instant(name: str, nullable: bool = False) -> sa.Column[sa.DateTime]:
    return sa.Column(name, sa.DateTime(timezone=True), nullable=nullable)


def _created(name: str) -> sa.Column[sa.DateTime]:
    return sa.Column(name, sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)


def _status(default: str) -> sa.Column[str]:
    return sa.Column("status", sa.Text, server_default=default, nullable=False)


def _version() -> sa.Column[int]:
    return sa.Column("version", sa.BigInteger, server_default=sa.text("1"), nullable=False)


def _fk(table: str, column: str, target: str) -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint([column], [f"{target}.id"], name=f"fk_{table}_{column}")


def _check(table: str, name: str, condition: str) -> sa.CheckConstraint:
    return sa.CheckConstraint(condition, name=op.f(f"ck_{table}_{name}"))


def _nonblank(column: str) -> str:
    return rf"{column} ~ '\S'"


def _decision(open_statuses: str, decider: str) -> str:
    return (
        f"(status IN ({open_statuses}) AND {decider} IS NULL AND decision_note IS NULL"
        " AND decided_at IS NULL)"
        f" OR (status NOT IN ({open_statuses}) AND {decider} IS NOT NULL AND decided_at IS NOT NULL"
        rf" AND decision_note IS NOT NULL AND decision_note ~ '\S')"
    )


def _window(start: str, cutoff: str) -> str:
    return f"{cutoff} BETWEEN {start} - INTERVAL '168 hours' AND {start} - INTERVAL '24 hours'"


def _create_tags() -> None:
    op.create_table(
        "tags",
        _id(),
        _text("name"),
        _created("created_at"),
        sa.PrimaryKeyConstraint("id", name="pk_tags"),
        _check("tags", "name_nonblank", _nonblank("name")),
    )
    op.create_index("uq_tags_normalized_name", "tags", [sa.text("lower(btrim(name))")], unique=True)


def _create_tag_requests() -> None:
    table = "tag_requests"
    op.create_table(
        table,
        _id(),
        _bigint("proposer_id"),
        _text("proposed_name"),
        _status("Pending"),
        _created("submitted_at"),
        _bigint("decided_by", nullable=True),
        _text("decision_note", nullable=True),
        _instant("decided_at", nullable=True),
        _bigint("approved_tag_id", nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_tag_requests"),
        sa.UniqueConstraint("approved_tag_id", name="uq_tag_requests_approved_tag_id"),
        _fk(table, "proposer_id", "users"),
        _fk(table, "decided_by", "users"),
        _fk(table, "approved_tag_id", "tags"),
        _check(table, "proposed_name_nonblank", _nonblank("proposed_name")),
        _check(table, "status", "status IN ('Pending', 'Approved', 'Rejected')"),
        _check(table, "decision_complete", _decision("'Pending'", "decided_by")),
        _check(
            table,
            "approved_tag_only_if_approved",
            "approved_tag_id IS NULL OR status = 'Approved'",
        ),
    )
    # Supplementary index, not listed in PA3 §5.3.2: implements the §5.2.8 rule that duplicate
    # pending proposals from the same account are prevented.
    op.create_index(
        "uq_tag_requests_pending",
        table,
        ["proposer_id", sa.text("lower(btrim(proposed_name))")],
        unique=True,
        postgresql_where=sa.text("status = 'Pending'"),
    )


def _create_events() -> None:
    table = "events"
    op.create_table(
        table,
        _id(),
        _bigint("owner_id"),
        _text("title"),
        _text("description"),
        _text("location"),
        _instant("starts_at"),
        _instant("ends_at"),
        sa.Column("capacity", sa.Integer, nullable=False),
        _instant("cutoff_at"),
        _text("image_url", nullable=True),
        _status("Draft"),
        _version(),
        _text("cancellation_reason", nullable=True),
        _instant("cancelled_at", nullable=True),
        _created("created_at"),
        sa.PrimaryKeyConstraint("id", name="pk_events"),
        _fk(table, "owner_id", "users"),
        _check(table, "title_nonblank", _nonblank("title")),
        _check(table, "description_nonblank", _nonblank("description")),
        _check(table, "location_nonblank", _nonblank("location")),
        _check(table, "capacity_positive", "capacity > 0"),
        _check(table, "image_url_nonblank", r"image_url IS NULL OR image_url ~ '\S'"),
        _check(
            table,
            "status",
            "status IN ('Draft', 'PendingApproval', 'Rejected', 'Published', 'Cancelled')",
        ),
        _check(table, "version_positive", "version >= 1"),
        _check(table, "ends_after_start", "ends_at > starts_at"),
        _check(table, "cutoff_window", _window("starts_at", "cutoff_at")),
        _check(
            table,
            "cancellation_complete",
            "(status = 'Cancelled' AND cancelled_at IS NOT NULL"
            r" AND cancellation_reason IS NOT NULL AND cancellation_reason ~ '\S')"
            " OR (status <> 'Cancelled' AND cancelled_at IS NULL AND cancellation_reason IS NULL)",
        ),
    )
    op.create_index(
        "ix_events_public_start",
        table,
        ["starts_at", "id"],
        postgresql_where=sa.text("status = 'Published'"),
    )
    op.create_index("ix_events_owner", table, ["owner_id", "status", "starts_at", "id"])


def _create_event_reviews() -> None:
    table = "event_reviews"
    op.create_table(
        table,
        _id(),
        _bigint("event_id"),
        _text("kind"),
        _status("PendingReview"),
        _bigint("base_event_version"),
        _version(),
        _text("proposed_title"),
        _text("proposed_description"),
        _text("proposed_location"),
        _instant("proposed_starts_at"),
        _instant("proposed_ends_at"),
        sa.Column("proposed_capacity", sa.Integer, nullable=False),
        _instant("proposed_cutoff_at"),
        _text("proposed_image_url", nullable=True),
        _created("submitted_at"),
        _bigint("reviewer_id", nullable=True),
        _text("decision_note", nullable=True),
        _instant("decided_at", nullable=True),
        _instant("invalidated_at", nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_event_reviews"),
        _fk(table, "event_id", "events"),
        _fk(table, "reviewer_id", "users"),
        _check(table, "kind", "kind IN ('InitialSubmission', 'PublishedRevision')"),
        _check(table, "status", "status IN ('PendingReview', 'InReview', 'Approved', 'Rejected')"),
        _check(table, "base_event_version_positive", "base_event_version >= 1"),
        _check(table, "version_positive", "version >= 1"),
        _check(table, "proposed_title_nonblank", _nonblank("proposed_title")),
        _check(table, "proposed_description_nonblank", _nonblank("proposed_description")),
        _check(table, "proposed_location_nonblank", _nonblank("proposed_location")),
        _check(table, "proposed_capacity_positive", "proposed_capacity > 0"),
        _check(
            table,
            "proposed_image_url_nonblank",
            r"proposed_image_url IS NULL OR proposed_image_url ~ '\S'",
        ),
        _check(table, "ends_after_start", "proposed_ends_at > proposed_starts_at"),
        _check(table, "cutoff_window", _window("proposed_starts_at", "proposed_cutoff_at")),
        _check(table, "decision_complete", _decision(OPEN_REVIEW, "reviewer_id")),
        _check(
            table,
            "invalidation_scope",
            f"invalidated_at IS NULL OR (kind = 'PublishedRevision' AND status IN ({OPEN_REVIEW}))",
        ),
    )
    op.create_index(
        "uq_event_reviews_open",
        table,
        ["event_id"],
        unique=True,
        postgresql_where=sa.text(OPEN_REVIEW_ROW),
    )
    op.create_index(
        "ix_event_reviews_queue",
        table,
        ["submitted_at", "id"],
        postgresql_where=sa.text(OPEN_REVIEW_ROW),
    )


def _create_tag_link(table: str, owner_column: str, owner_table: str) -> None:
    op.create_table(
        table,
        _bigint(owner_column),
        _bigint("tag_id"),
        sa.PrimaryKeyConstraint(owner_column, "tag_id", name=f"pk_{table}"),
        _fk(table, owner_column, owner_table),
        _fk(table, "tag_id", "tags"),
    )


def upgrade() -> None:
    _create_tags()
    _create_tag_requests()
    _create_events()
    _create_tag_link("event_tags", "event_id", "events")
    op.create_index("ix_event_tags_tag", "event_tags", ["tag_id", "event_id"])
    _create_event_reviews()
    _create_tag_link("review_tags", "review_id", "event_reviews")


def downgrade() -> None:
    # Indexes are dropped together with their tables.
    for table in ("review_tags", "event_reviews", "event_tags", "events", "tag_requests", "tags"):
        op.drop_table(table)
