"""Checks that the test environment really is PostgreSQL 15 (PA3 ADR-001)."""

import os

import pytest
from sqlalchemy import create_engine, text


def test_database_is_postgresql_15() -> None:
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        if os.environ.get("CI"):
            pytest.fail("TEST_DATABASE_URL must be set in CI")
        pytest.skip("TEST_DATABASE_URL is not set")

    engine = create_engine(url)
    with engine.connect() as connection:
        version = connection.execute(text("SHOW server_version_num")).scalar_one()
    engine.dispose()

    assert 150000 <= int(version) < 160000
