"""PostgreSQL fixtures. Tests drop every table, so they only accept a `*_test` database."""

import os
import secrets
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic.config import Config
from sqlalchemy import Connection, Engine, make_url

from alembic import command
from app.core.config import get_security_settings, get_settings
from app.core.database import build_engine

BACKEND = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def database_url() -> str:
    url = os.environ.get("TEST_DATABASE_URL")
    if url:
        if not (make_url(url).database or "").endswith("_test"):
            pytest.fail("TEST_DATABASE_URL must name a database ending in _test")
        return url
    if os.environ.get("CI"):
        pytest.fail("TEST_DATABASE_URL must be set in CI")
    pytest.skip("TEST_DATABASE_URL is not set")


@pytest.fixture(scope="module")
def alembic_config(database_url: str) -> Iterator[Config]:
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("DATABASE_URL", database_url)
        get_settings.cache_clear()
        config = Config(BACKEND / "alembic.ini")
        config.set_main_option("script_location", str(BACKEND / "alembic"))
        yield config
    get_settings.cache_clear()


@pytest.fixture(scope="module")
def engine(alembic_config: Config, database_url: str) -> Iterator[Engine]:
    command.upgrade(alembic_config, "head")
    engine = build_engine(database_url)
    yield engine
    engine.dispose()
    command.downgrade(alembic_config, "base")


@pytest.fixture
def db(engine: Engine) -> Iterator[Connection]:
    """A connection whose work is always rolled back."""
    with engine.connect() as connection:
        transaction = connection.begin()
        yield connection
        transaction.rollback()


@pytest.fixture
def scheduler_credentials(database_url: str, monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    """Use the guarded integration DB and fresh credentials for the default application."""
    secret = secrets.token_hex(32)
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("JWT_SECRET", secrets.token_hex(32))
    monkeypatch.setenv("SCHEDULER_SECRET", secret)
    get_settings.cache_clear()
    get_security_settings.cache_clear()
    try:
        yield secret
    finally:
        get_settings.cache_clear()
        get_security_settings.cache_clear()
