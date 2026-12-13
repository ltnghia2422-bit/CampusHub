"""Identity tables (PA3 §5.2.2-5.2.6, index from §5.3.2).

Revision ID: 0001
Revises:
Create Date: 2026-12-05
"""

import sqlalchemy as sa

from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | None = None
depends_on: str | None = None


def _id() -> sa.Column[int]:
    return sa.Column("id", sa.BigInteger, sa.Identity(), nullable=False)


def _timestamp(name: str) -> sa.Column[sa.DateTime]:
    return sa.Column(name, sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False)


def _user_fk(table: str, column: str) -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint([column], ["users.id"], name=f"fk_{table}_{column}")


def upgrade() -> None:
    op.create_table(
        "eligible_students",
        sa.Column("mssv", sa.Text, nullable=False),
        sa.PrimaryKeyConstraint("mssv", name="pk_eligible_students"),
        sa.CheckConstraint(
            r"mssv ~ '\S' AND mssv !~ '^\s|\s$'", name=op.f("ck_eligible_students_mssv_trimmed")
        ),
    )
    op.create_table(
        "users",
        _id(),
        sa.Column("email", sa.Text, nullable=False),
        sa.Column("full_name", sa.Text, nullable=False),
        sa.Column("password_hash", sa.Text, nullable=False),
        sa.Column("status", sa.Text, server_default="Active", nullable=False),
        sa.Column("mssv", sa.Text, nullable=True),
        sa.Column("organizer_enabled", sa.Boolean, server_default=sa.text("false"), nullable=False),
        sa.Column("admin_enabled", sa.Boolean, server_default=sa.text("false"), nullable=False),
        _timestamp("created_at"),
        sa.PrimaryKeyConstraint("id", name="pk_users"),
        sa.UniqueConstraint("email", name="uq_users_email"),
        sa.UniqueConstraint("mssv", name="uq_users_mssv"),
        sa.ForeignKeyConstraint(["mssv"], ["eligible_students.mssv"], name="fk_users_mssv"),
        sa.CheckConstraint(
            r"email ~ '\S' AND email !~ '^\s|\s$' AND email = lower(email)",
            name=op.f("ck_users_email_normalized"),
        ),
        sa.CheckConstraint(r"full_name ~ '\S'", name=op.f("ck_users_full_name_nonblank")),
        sa.CheckConstraint(r"password_hash ~ '\S'", name=op.f("ck_users_password_hash_nonblank")),
        sa.CheckConstraint("status IN ('Active', 'Disabled')", name=op.f("ck_users_status")),
    )
    op.create_table(
        "organizer_requests",
        _id(),
        sa.Column("applicant_id", sa.BigInteger, nullable=False),
        sa.Column("request_note", sa.Text, nullable=True),
        sa.Column("status", sa.Text, server_default="Pending", nullable=False),
        _timestamp("submitted_at"),
        sa.Column("decided_by", sa.BigInteger, nullable=True),
        sa.Column("decision_note", sa.Text, nullable=True),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_organizer_requests"),
        _user_fk("organizer_requests", "applicant_id"),
        _user_fk("organizer_requests", "decided_by"),
        sa.CheckConstraint(
            r"request_note IS NULL OR request_note ~ '\S'",
            name=op.f("ck_organizer_requests_request_note_nonblank"),
        ),
        sa.CheckConstraint(
            "status IN ('Pending', 'Approved', 'Rejected')",
            name=op.f("ck_organizer_requests_status"),
        ),
        sa.CheckConstraint(
            "(status = 'Pending' AND decided_by IS NULL AND decision_note IS NULL"
            " AND decided_at IS NULL)"
            " OR (status <> 'Pending' AND decided_by IS NOT NULL AND decided_at IS NOT NULL"
            r" AND decision_note IS NOT NULL AND decision_note ~ '\S')",
            name=op.f("ck_organizer_requests_decision_complete"),
        ),
    )
    op.create_index(
        "uq_organizer_requests_pending",
        "organizer_requests",
        ["applicant_id"],
        unique=True,
        postgresql_where=sa.text("status = 'Pending'"),
    )
    op.create_table(
        "identity_actions",
        _id(),
        sa.Column("admin_id", sa.BigInteger, nullable=False),
        sa.Column("target_user_id", sa.BigInteger, nullable=False),
        sa.Column("note", sa.Text, nullable=False),
        _timestamp("occurred_at"),
        sa.Column("before_mssv", sa.Text, nullable=True),
        sa.Column("after_mssv", sa.Text, nullable=True),
        sa.Column("before_organizer", sa.Boolean, nullable=False),
        sa.Column("after_organizer", sa.Boolean, nullable=False),
        sa.Column("before_admin", sa.Boolean, nullable=False),
        sa.Column("after_admin", sa.Boolean, nullable=False),
        sa.Column("before_status", sa.Text, nullable=False),
        sa.Column("after_status", sa.Text, nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_identity_actions"),
        _user_fk("identity_actions", "admin_id"),
        _user_fk("identity_actions", "target_user_id"),
        sa.CheckConstraint(r"note ~ '\S'", name=op.f("ck_identity_actions_note_nonblank")),
        sa.CheckConstraint(
            "before_status IN ('Active', 'Disabled')",
            name=op.f("ck_identity_actions_before_status"),
        ),
        sa.CheckConstraint(
            "after_status IN ('Active', 'Disabled')",
            name=op.f("ck_identity_actions_after_status"),
        ),
    )
    op.create_table(
        "token_revocations",
        sa.Column("token_id", sa.Text, nullable=False),
        sa.Column("user_id", sa.BigInteger, nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        _timestamp("revoked_at"),
        sa.PrimaryKeyConstraint("token_id", name="pk_token_revocations"),
        _user_fk("token_revocations", "user_id"),
        sa.CheckConstraint(r"token_id ~ '\S'", name=op.f("ck_token_revocations_token_id_nonblank")),
    )


def downgrade() -> None:
    op.drop_table("token_revocations")
    op.drop_table("identity_actions")
    op.drop_index("uq_organizer_requests_pending", table_name="organizer_requests")
    op.drop_table("organizer_requests")
    op.drop_table("users")
    op.drop_table("eligible_students")
