"""FR-44 email notification preference on users (F06-EXT)."""

import sqlalchemy as sa

from alembic import op

revision = "0005_email_notifications"
down_revision = "0004_attendance"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "email_notifications_enabled",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("true"),
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "email_notifications_enabled")
