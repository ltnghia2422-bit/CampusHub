"""F09-A endpoints under /api/students/me/todos. The router only validates and delegates."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response, status
from pydantic import AliasChoices

from app.auth.dependencies import get_current_principal, get_identity_service
from app.auth.principal import Principal
from app.auth.service import IdentityService
from app.core.clock import Clock, get_clock
from app.core.database import get_store
from app.core.errors import ErrorResponse
from app.core.store import SQLAlchemyStore
from app.todos.repository import TodoRepository
from app.todos.schemas import AcademicYear, Semester, TodoCreate, TodoList, TodoUpdate, TodoView
from app.todos.service import TodoService

router = APIRouter(
    prefix="/api/students/me/todos",
    tags=["todos"],
    responses={code: {"model": ErrorResponse} for code in (401, 403, 422)},
)

TodoId = Annotated[int, Path(alias="todoId", gt=0, le=2**63 - 1)]
Caller = Annotated[Principal, Depends(get_current_principal)]


def todo_service(
    store: Annotated[SQLAlchemyStore, Depends(get_store)],
    identity: Annotated[IdentityService, Depends(get_identity_service)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> TodoService:
    return TodoService(store, TodoRepository(), identity, clock)


Service = Annotated[TodoService, Depends(todo_service)]


@router.post("", status_code=status.HTTP_201_CREATED, response_model_by_alias=True)
def create_todo(principal: Caller, service: Service, payload: TodoCreate) -> TodoView:
    return service.create(principal, payload)


@router.get("", response_model_by_alias=True)
def list_todos(
    principal: Caller,
    service: Service,
    academic_year: Annotated[
        AcademicYear | None,
        # `academicYear` follows the API convention of Registrations, Notifications and F07;
        # the advanced-features specification writes `academic_year`, so both are accepted.
        Query(validation_alias=AliasChoices("academicYear", "academic_year")),
    ] = None,
    semester: Semester | None = None,
) -> TodoList:
    return service.list_todos(principal, academic_year, semester)


@router.patch("/{todoId}", response_model_by_alias=True, responses={404: {"model": ErrorResponse}})
def update_todo(
    todo_id: TodoId, principal: Caller, service: Service, payload: TodoUpdate
) -> TodoView:
    return service.update(principal, todo_id, payload)


@router.delete(
    "/{todoId}", status_code=status.HTTP_204_NO_CONTENT, responses={404: {"model": ErrorResponse}}
)
def delete_todo(todo_id: TodoId, principal: Caller, service: Service) -> Response:
    service.delete(principal, todo_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
