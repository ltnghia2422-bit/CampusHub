"""CH-804: keep the same per-worker connection budget when tuning reuse."""

from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from app.core import database
from app.core.config import Settings

URL = "postgresql+psycopg://localhost/qa_tc88_test"


@pytest.mark.parametrize(("value", "expected"), [(None, 5), ("1", 1), ("15", 15)])
def test_pool_budget(monkeypatch: pytest.MonkeyPatch, value: str | None, expected: int) -> None:
    monkeypatch.setenv("DATABASE_URL", URL)
    if value is None:
        monkeypatch.delenv("DB_POOL_SIZE", raising=False)
    else:
        monkeypatch.setenv("DB_POOL_SIZE", value)
    monkeypatch.setattr(database, "get_settings", Settings)
    capture = Mock(wraps=database.create_engine)
    monkeypatch.setattr(database, "create_engine", capture)
    engine = database._engine.__wrapped__()
    try:
        capture.assert_called_once_with(
            URL,
            pool_size=expected,
            max_overflow=15 - expected,
            pool_pre_ping=True,
            hide_parameters=True,
        )
    finally:
        engine.dispose()


@pytest.mark.parametrize("size", [-1, 0, 16])
def test_pool_size_out_of_range(monkeypatch: pytest.MonkeyPatch, size: int) -> None:
    monkeypatch.setenv("DATABASE_URL", URL)
    monkeypatch.setenv("DB_POOL_SIZE", str(size))
    with pytest.raises(ValidationError):
        Settings()
    with pytest.raises(ValueError, match="Invalid database pool size"):
        database.build_engine(URL, pool_size=size)
