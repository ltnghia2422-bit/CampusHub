"""Declarative base shared by all table mappings. Tables arrive with CH-007a/b/c."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for every ORM model."""
