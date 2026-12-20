"""F09-A personal to-do items (PA2 FR-57). Optional extension, see change request #180."""

from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, Identity, Index, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base
from app.models.constraints import nonblank, trimmed

TITLE_MAX = 200
DESCRIPTION_MAX = 2000


class StudentTodo(Base):
    __tablename__ = "student_todos"
    __table_args__ = (
        CheckConstraint(
            f"{nonblank('title')} AND {trimmed('title')} AND char_length(title) <= {TITLE_MAX}",
            name="title",
        ),
        CheckConstraint(
            f"description IS NULL OR char_length(description) <= {DESCRIPTION_MAX}",
            name="description",
        ),
        CheckConstraint(r"academic_year ~ '^\d{4}-\d{4}$'", name="academic_year"),
        CheckConstraint("semester IN ('1', '2', '3')", name="semester"),
        Index("ix_student_todos_scope", "user_id", "academic_year", "semester", "id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    academic_year: Mapped[str]
    semester: Mapped[str]
    title: Mapped[str]
    description: Mapped[str | None]
    due_date: Mapped[datetime | None]
    is_completed: Mapped[bool] = mapped_column(server_default=text("false"))
    related_event_id: Mapped[int | None] = mapped_column(ForeignKey("events.id"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now())
