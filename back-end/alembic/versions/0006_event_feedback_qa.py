"""F12-A event_feedbacks and F12-B event_inquiries tables (FR-64, FR-65)."""

import sqlalchemy as sa

from alembic import op

revision = "0006_event_feedback_qa"
down_revision = "0005_email_notifications"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "event_feedbacks",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("event_id", sa.BigInteger(), sa.ForeignKey("events.id"), nullable=False),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("rating", sa.Integer(), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("rating >= 1 AND rating <= 5", name="ck_event_feedbacks_rating_range"),
        sa.PrimaryKeyConstraint("id", name="pk_event_feedbacks"),
        sa.UniqueConstraint("event_id", "user_id", name="uq_event_feedbacks_event_user"),
    )
    op.create_index(
        "ix_event_feedbacks_event_created",
        "event_feedbacks",
        ["event_id", "created_at"],
        unique=False,
    )

    op.create_table(
        "event_inquiries",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("event_id", sa.BigInteger(), sa.ForeignKey("events.id"), nullable=False),
        sa.Column("asker_id", sa.BigInteger(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("answer", sa.Text(), nullable=True),
        sa.Column("answered_by", sa.BigInteger(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("answered_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "length(btrim(question)) > 0",
            name="ck_event_inquiries_question_nonempty",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_event_inquiries"),
    )
    op.create_index(
        "ix_event_inquiries_event_created",
        "event_inquiries",
        ["event_id", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_event_inquiries_event_created", table_name="event_inquiries")
    op.drop_table("event_inquiries")
    op.drop_index("ix_event_feedbacks_event_created", table_name="event_feedbacks")
    op.drop_table("event_feedbacks")
