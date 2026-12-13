import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.core.errors import (
    AppError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
    register_error_handlers,
)


class Credentials(BaseModel):
    password: int


def build_client(error: Exception | None = None) -> TestClient:
    app = FastAPI()
    register_error_handlers(app)

    @app.get("/fail")
    def fail() -> None:
        assert error is not None
        raise error

    @app.post("/login")
    def login(credentials: Credentials) -> None:
        return None

    return TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize(
    ("error", "status", "code"),
    [
        (AppError("no"), 400, "bad_request"),
        (UnauthorizedError("no"), 401, "unauthorized"),
        (ForbiddenError("no"), 403, "forbidden"),
        (NotFoundError("no"), 404, "not_found"),
        (ConflictError("no", code="event_full"), 409, "event_full"),
    ],
)
def test_application_errors_share_one_shape(error: AppError, status: int, code: str) -> None:
    response = build_client(error).get("/fail")

    assert response.status_code == status
    assert response.json() == {"error": {"code": code, "message": "no"}}


def test_unknown_route_uses_the_same_shape() -> None:
    response = build_client().get("/missing")

    assert response.status_code == 404
    assert response.json() == {"error": {"code": "not_found", "message": "Not Found"}}


def test_validation_error_names_the_field_without_echoing_input() -> None:
    response = build_client().post("/login", json={"password": "hunter2-secret"})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert response.json()["error"]["fields"][0]["field"] == "body.password"
    assert "hunter2-secret" not in response.text


def test_unexpected_error_does_not_leak_details() -> None:
    response = build_client(RuntimeError("db password is x")).get("/fail")

    assert response.status_code == 500
    assert response.json() == {
        "error": {"code": "internal_error", "message": "Unexpected server error."}
    }
