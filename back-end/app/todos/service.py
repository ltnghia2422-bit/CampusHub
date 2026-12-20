"""F09-A rules: Student only, own items only, optional link to a Published event."""

from dataclasses import dataclass
from http import HTTPStatus

from app.auth.principal import Principal
from app.auth.service import IdentityService, forbidden
from app.core.clock import APP_TIMEZONE, Clock
from app.core.errors import AppError, NotFoundError
from app.core.store import TransactionalStore, Tx, transaction
from app.models.todos import StudentTodo
from app.todos.repository import TodoRepository
from app.todos.schemas import TodoCreate, TodoList, TodoUpdate, TodoView, local


class TodoValidationError(AppError):
    status_code = HTTPStatus.UNPROCESSABLE_ENTITY
    code = "validation_error"


def _not_found() -> NotFoundError:
    return NotFoundError("To-do item not found.")


def _view(todo: StudentTodo) -> TodoView:
    return TodoView(
        id=todo.id,
        academic_year=todo.academic_year,
        semester=todo.semester,
        title=todo.title,
        description=todo.description,
        due_date=local(todo.due_date),
        is_completed=todo.is_completed,
        related_event_id=todo.related_event_id,
        created_at=todo.created_at.astimezone(APP_TIMEZONE),
        updated_at=todo.updated_at.astimezone(APP_TIMEZONE),
    )


@dataclass(frozen=True)
class TodoService:
    store: TransactionalStore[Tx]
    repo: TodoRepository
    identity: IdentityService
    clock: Clock

    def _student(self, tx: Tx, principal: Principal) -> int:
        """Active account with an MSSV, read again on every request (ADR-003)."""
        account = self.identity.require_active(tx, principal)
        if account.mssv is None:
            raise forbidden()
        return principal.user_id

    def _require_published(self, tx: Tx, event_id: int) -> None:
        if not self.repo.published(tx, event_id):
            raise TodoValidationError("The event must exist and be Published.")

    def create(self, principal: Principal, data: TodoCreate) -> TodoView:
        with transaction(self.store) as tx:
            user_id = self._student(tx, principal)
            if data.related_event_id is not None:
                self._require_published(tx, data.related_event_id)
            todo = self.repo.add(tx, user_id, self.clock.now(), data.model_dump())
            return _view(todo)

    def list_todos(
        self, principal: Principal, academic_year: str | None, semester: str | None
    ) -> TodoList:
        with transaction(self.store) as tx:
            user_id = self._student(tx, principal)
            rows = self.repo.list_for(tx, user_id, academic_year, semester)
            return TodoList(items=[_view(row) for row in rows])

    def update(self, principal: Principal, todo_id: int, data: TodoUpdate) -> TodoView:
        with transaction(self.store) as tx:
            user_id = self._student(tx, principal)
            todo = self.repo.lock(tx, user_id, todo_id)
            if todo is None:
                raise _not_found()
            changes = data.model_dump(exclude_unset=True)
            link = changes.get("related_event_id")
            if link is not None and link != todo.related_event_id:
                self._require_published(tx, link)
            for name, value in changes.items():
                setattr(todo, name, value)
            todo.updated_at = self.clock.now()
            tx.session.flush()
            return _view(todo)

    def delete(self, principal: Principal, todo_id: int) -> None:
        with transaction(self.store) as tx:
            user_id = self._student(tx, principal)
            if not self.repo.remove(tx, user_id, todo_id):
                raise _not_found()
