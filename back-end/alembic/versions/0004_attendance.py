"""FR-56 attendance for the current registration cycle."""

import sqlalchemy as sa

from alembic import op

revision = "0004_attendance"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "participations", sa.Column("attended_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.add_column("participations", sa.Column("attended_by", sa.BigInteger(), nullable=True))
    op.create_foreign_key(
        "fk_participations_attended_by", "participations", "users", ["attended_by"], ["id"]
    )
    op.create_check_constraint(
        "attendance_pair",
        "participations",
        "(attended_at IS NULL AND attended_by IS NULL) OR "
        "(attended_at IS NOT NULL AND attended_by IS NOT NULL AND status = 'Registered')",
    )


def downgrade() -> None:
    op.drop_constraint(op.f("ck_participations_attendance_pair"), "participations", type_="check")
    op.drop_constraint("fk_participations_attended_by", "participations", type_="foreignkey")
    op.drop_column("participations", "attended_by")
    op.drop_column("participations", "attended_at")
