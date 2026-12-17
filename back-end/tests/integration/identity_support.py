"""Committed accounts and signed tokens for the identity integration tests."""

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

from pydantic import SecretStr
from sqlalchemy import Engine, insert, update
from support import add_user

from app.core.clock import FixedClock
from app.core.tokens import IssuedToken, TokenService
from app.models import EligibleStudent, TokenRevocation, User

T0 = datetime(2030, 1, 10, 2, 0, tzinfo=UTC)
SECRET = "integration-test-signing-secret-32b!"  # noqa: S105 (test only)


def tokens_for(clock: FixedClock) -> TokenService:
    return TokenService(SecretStr(SECRET), clock)


def account(engine: Engine, *, student: bool = False, **values: Any) -> int:
    tag = uuid4().hex
    with engine.begin() as db:
        if student:
            db.execute(insert(EligibleStudent).values(mssv=tag))
            values["mssv"] = tag
        return add_user(db, f"{tag}@example.com", **values)


def change(engine: Engine, user_id: int, **values: Any) -> None:
    with engine.begin() as db:
        db.execute(update(User).where(User.id == user_id).values(**values))


def revoke(engine: Engine, issued: IssuedToken) -> None:
    with engine.begin() as db:
        db.execute(
            insert(TokenRevocation).values(
                token_id=issued.claims.token_id,
                user_id=issued.claims.user_id,
                expires_at=issued.claims.issued_at + timedelta(hours=1),
            )
        )
