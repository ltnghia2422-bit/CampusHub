"""F09-A student to-do items (PA2 FR-57). Additive; see change request #180.

Revision ID: 0006_student_todos
Revises: 0005_email_notifications
Create Date: 2026-12-20
"""

import sqlalchemy as sa

from alembic import op

revision = "0006_student_todos"
down_revision = "0005_email_notifications"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "student_todos",
        sa.Column("id", sa.BigInteger, sa.Identity(), nullable=False),
        sa.Column("user_id", sa.BigInteger, nullable=False),
        sa.Column("academic_year", sa.Text, nullable=False),
        sa.Column("semester", sa.Text, nullable=False),
        sa.Column("title", sa.Text, nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("due_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_completed", sa.Boolean, server_default=sa.text("false"), nullable=False),
        sa.Column("related_event_id", sa.BigInteger, nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.PrimaryKeyConstraint("id", name="pk_student_todos"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_student_todos_user_id"),
        sa.ForeignKeyConstraint(
            ["related_event_id"], ["events.id"], name="fk_student_todos_related_event_id"
        ),
        sa.CheckConstraint(
            r"title ~ '\S' AND title !~ '^\s|\s$' AND char_length(title) <= 200",
            name=op.f("ck_student_todos_title"),
        ),
        sa.CheckConstraint(
            "description IS NULL OR char_length(description) <= 2000",
            name=op.f("ck_student_todos_description"),
        ),
        sa.CheckConstraint(
            r"academic_year ~ '^\d{4}-\d{4}$'", name=op.f("ck_student_todos_academic_year")
        ),
        sa.CheckConstraint("semester IN ('1', '2', '3')", name=op.f("ck_student_todos_semester")),
    )
    op.create_index(
        "ix_student_todos_scope",
        "student_todos",
        ["user_id", "academic_year", "semester", "id"],
    )


def downgrade() -> None:
    op.drop_index("ix_student_todos_scope", table_name="student_todos")
    op.drop_table("student_todos")
