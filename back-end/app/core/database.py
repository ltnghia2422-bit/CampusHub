"""Engine, session factory and the application's store (CMP-07)."""

from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import MAX_POOL_CONNECTIONS, get_settings
from app.core.store import SQLAlchemyStore


def build_engine(url: str, *, pool_size: int = 5) -> Engine:
    # hide_parameters keeps values such as password hashes out of error messages and logs.
    # A zero QueuePool size means unlimited, so guard direct callers too.
    if not 1 <= pool_size <= MAX_POOL_CONNECTIONS:
        raise ValueError("Invalid database pool size")
    return create_engine(
        url,
        pool_pre_ping=True,
        hide_parameters=True,
        pool_size=pool_size,
        max_overflow=MAX_POOL_CONNECTIONS - pool_size,
    )


def build_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(engine, expire_on_commit=False)


@lru_cache
def _engine() -> Engine:
    settings = get_settings()
    return build_engine(settings.database_url.get_secret_value(), pool_size=settings.db_pool_size)


def get_store() -> SQLAlchemyStore:
    """FastAPI dependency; one engine and pool per process."""
    return SQLAlchemyStore(build_session_factory(_engine()))
