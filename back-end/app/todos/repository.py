"""Only place of F09-A that talks to the database."""

from collections.abc import Mapping
from datetime import datetime
from typing import Any

from sqlalchemy import delete, select

from app.core.store import Tx
from app.models.events import Event, EventStatus
from app.models.todos import StudentTodo


class TodoRepository:
    def published(self, tx: Tx, event_id: int) -> bool:
        stmt = select(Event.id).where(Event.id == event_id, Event.status == EventStatus.PUBLISHED)
        return tx.session.scalar(stmt) is not None

    def add(self, tx: Tx, user_id: int, now: datetime, values: Mapping[str, Any]) -> StudentTodo:
        todo = StudentTodo(user_id=user_id, created_at=now, updated_at=now, **values)
        tx.session.add(todo)
        tx.session.flush()
        return todo

    def lock(self, tx: Tx, user_id: int, todo_id: int) -> StudentTodo | None:
        """The caller's own item, locked so two edits of one item apply one after the other."""
        stmt = (
            select(StudentTodo)
            .where(StudentTodo.id == todo_id, StudentTodo.user_id == user_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return tx.session.scalar(stmt)

    def list_for(
        self, tx: Tx, user_id: int, academic_year: str | None, semester: str | None
    ) -> list[StudentTodo]:
        stmt = select(StudentTodo).where(StudentTodo.user_id == user_id)
        if academic_year is not None:
            stmt = stmt.where(StudentTodo.academic_year == academic_year)
        if semester is not None:
            stmt = stmt.where(StudentTodo.semester == semester)
        stmt = stmt.order_by(StudentTodo.academic_year.desc(), StudentTodo.semester, StudentTodo.id)
        return list(tx.session.scalars(stmt))

    def remove(self, tx: Tx, user_id: int, todo_id: int) -> bool:
        stmt = delete(StudentTodo).where(StudentTodo.id == todo_id, StudentTodo.user_id == user_id)
        return bool(tx.session.execute(stmt).rowcount)  # type: ignore[attr-defined]
