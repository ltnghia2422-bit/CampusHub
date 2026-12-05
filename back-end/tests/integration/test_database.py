"""The test environment is PostgreSQL 15 (PA3 ADR-001) and transactions are atomic there."""

from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, text

from app.core.database import build_engine, build_session_factory
from app.core.store import SQLAlchemyStore, transaction


@pytest.fixture
def engine(database_url: str) -> Iterator[Engine]:
    engine = build_engine(database_url)
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE tx_probe (value integer)"))
    yield engine
    with engine.begin() as connection:
        connection.execute(text("DROP TABLE tx_probe"))
    engine.dispose()


def count_rows(engine: Engine) -> int:
    with engine.connect() as connection:
        return int(connection.execute(text("SELECT count(*) FROM tx_probe")).scalar_one())


def test_database_is_postgresql_15(engine: Engine) -> None:
    with engine.connect() as connection:
        version = int(connection.execute(text("SHOW server_version_num")).scalar_one())

    assert 150000 <= version < 160000


def test_transaction_commits_all_writes_together(engine: Engine) -> None:
    store = SQLAlchemyStore(build_session_factory(engine))

    with transaction(store) as tx:
        tx.session.execute(text("INSERT INTO tx_probe VALUES (1), (2)"))
        assert count_rows(engine) == 0

    assert count_rows(engine) == 2


def test_transaction_rolls_back_every_write_on_error(engine: Engine) -> None:
    store = SQLAlchemyStore(build_session_factory(engine))

    with pytest.raises(RuntimeError), transaction(store) as tx:
        tx.session.execute(text("INSERT INTO tx_probe VALUES (1)"))
        raise RuntimeError("business rule failed")

    assert count_rows(engine) == 0
