"""Engine, session factory and the application's store (CMP-07)."""

from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.core.store import SQLAlchemyStore


def build_engine(url: str) -> Engine:
    # hide_parameters keeps values such as password hashes out of error messages and logs.
    return create_engine(url, pool_pre_ping=True, hide_parameters=True)


def build_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(engine, expire_on_commit=False)


@lru_cache
def _engine() -> Engine:
    return build_engine(get_settings().database_url.get_secret_value())


def get_store() -> SQLAlchemyStore:
    """FastAPI dependency; one engine and pool per process."""
    return SQLAlchemyStore(build_session_factory(_engine()))
