"""One error shape for every response: {"error": {"code", "message", "fields"?}}."""

import logging
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from starlette.exceptions import HTTPException

logger = logging.getLogger(__name__)


class FieldError(BaseModel):
    field: str
    message: str


class ErrorDetail(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    code: str
    message: str
    fields: list[FieldError] | None = None
    retry_after_seconds: int | None = Field(default=None, alias="retryAfterSeconds")


class ErrorResponse(BaseModel):
    error: ErrorDetail


class AppError(Exception):
    """A failure the client may be told about. Services raise subclasses of this."""

    status_code: int = HTTPStatus.BAD_REQUEST
    code: str = "bad_request"
    retry_after_seconds: int | None = None  # sent as Retry-After and retryAfterSeconds

    def __init__(self, message: str, code: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.code = code or type(self).code


class UnauthorizedError(AppError):
    status_code = HTTPStatus.UNAUTHORIZED
    code = "unauthorized"


class ForbiddenError(AppError):
    status_code = HTTPStatus.FORBIDDEN
    code = "forbidden"


class NotFoundError(AppError):
    status_code = HTTPStatus.NOT_FOUND
    code = "not_found"


class ConflictError(AppError):
    status_code = HTTPStatus.CONFLICT
    code = "conflict"


def _response(
    status_code: int, detail: ErrorDetail, headers: dict[str, str] | None = None
) -> JSONResponse:
    body = ErrorResponse(error=detail).model_dump(exclude_none=True, by_alias=True)
    return JSONResponse(body, status_code=status_code, headers=headers)


async def _handle_app_error(_: Request, exc: AppError) -> JSONResponse:
    wait = exc.retry_after_seconds
    detail = ErrorDetail(code=exc.code, message=exc.message, retry_after_seconds=wait)
    headers = None if wait is None else {"Retry-After": str(wait)}
    return _response(exc.status_code, detail, headers)


async def _handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    # Only location and message: the rejected input may contain a password.
    fields = [
        FieldError(field=".".join(str(part) for part in error["loc"]), message=error["msg"])
        for error in exc.errors()
    ]
    detail = ErrorDetail(code="validation_error", message="Invalid request.", fields=fields)
    return _response(HTTPStatus.UNPROCESSABLE_ENTITY, detail)


async def _handle_http_error(_: Request, exc: HTTPException) -> JSONResponse:
    code = HTTPStatus(exc.status_code).phrase.lower().replace(" ", "_")
    detail = ErrorDetail(code=code, message=str(exc.detail))
    return _response(exc.status_code, detail, dict(exc.headers or {}))


async def _handle_unexpected_error(_: Request, exc: Exception) -> JSONResponse:
    logger.error("Unhandled error", exc_info=exc)
    detail = ErrorDetail(code="internal_error", message="Unexpected server error.")
    return _response(HTTPStatus.INTERNAL_SERVER_ERROR, detail)


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _handle_app_error)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, _handle_validation_error)  # type: ignore[arg-type]
    app.add_exception_handler(HTTPException, _handle_http_error)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, _handle_unexpected_error)
