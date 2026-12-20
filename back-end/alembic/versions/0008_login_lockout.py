"""FR-04 / BR-18 optional login lockout counters on users (F01-EXT, change request #180)."""

import sqlalchemy as sa

from alembic import op

revision = "0008_login_lockout"
down_revision = "0007_event_feedback_qa"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "failed_login_attempts", sa.Integer(), nullable=False, server_default=sa.text("0")
        ),
    )
    op.add_column("users", sa.Column("locked_until", sa.DateTime(timezone=True), nullable=True))
    op.create_check_constraint(
        "failed_login_attempts_nonnegative", "users", "failed_login_attempts >= 0"
    )


def downgrade() -> None:
    op.drop_constraint("failed_login_attempts_nonnegative", "users", type_="check")
    op.drop_column("users", "locked_until")
    op.drop_column("users", "failed_login_attempts")
