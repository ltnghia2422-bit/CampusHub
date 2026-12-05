"""Alembic environment. The database URL comes only from DATABASE_URL."""

from sqlalchemy import create_engine

from alembic import context
from app.core.config import get_settings
from app.models.base import Base


def run_migrations() -> None:
    url = get_settings().database_url.get_secret_value()
    if context.is_offline_mode():
        context.configure(url=url, target_metadata=Base.metadata, literal_binds=True)
        with context.begin_transaction():
            context.run_migrations()
        return
    engine = create_engine(url)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


run_migrations()
