"""CORS (CH-807, #65, #67; PA3 §3.5; PA2 NFR-06): only the configured frontend origins."""

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config import CorsSettings
from app.main import create_app

ALLOWED = "https://campushub.example.edu"
OTHER = "https://evil.example.com"


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("CORS_ALLOW_ORIGINS", f"{ALLOWED}, http://localhost:5173")
    return TestClient(create_app())


def test_default_origin_is_the_local_frontend(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CORS_ALLOW_ORIGINS", raising=False)
    assert CorsSettings().origins == ["http://localhost:5173"]


def test_an_allowed_origin_is_echoed_and_never_with_credentials(client: TestClient) -> None:
    response = client.get("/health", headers={"Origin": ALLOWED})
    assert response.headers["access-control-allow-origin"] == ALLOWED
    assert "access-control-allow-credentials" not in response.headers


def test_another_origin_gets_no_cors_headers(client: TestClient) -> None:
    response = client.get("/health", headers={"Origin": OTHER})
    assert "access-control-allow-origin" not in response.headers


def test_preflight_from_an_allowed_origin_lists_methods_and_headers(client: TestClient) -> None:
    response = client.options(
        "/api/auth/login",
        headers={
            "Origin": ALLOWED,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization, content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == ALLOWED
    assert "POST" in response.headers["access-control-allow-methods"]


def test_preflight_from_another_origin_is_refused(client: TestClient) -> None:
    response = client.options(
        "/api/auth/login",
        headers={"Origin": OTHER, "Access-Control-Request-Method": "POST"},
    )
    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_preflight_refuses_a_header_that_is_not_allowed(client: TestClient) -> None:
    response = client.options(
        "/api/auth/login",
        headers={
            "Origin": ALLOWED,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "x-scheduler-secret",
        },
    )
    assert response.status_code == 400


@pytest.mark.parametrize(
    "value",
    [
        "*",
        "http://a.example.com,*",
        "https://*.example.com",
        "ftp://a.example.com",
        "",
        " , ",
        "https://a.example.com/app",
        "campushub.example.edu",
    ],
)
def test_wildcards_and_malformed_origins_are_rejected(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv("CORS_ALLOW_ORIGINS", value)
    with pytest.raises(ValidationError):
        CorsSettings()
