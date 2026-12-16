"""Database access for auth; the only layer of this module that touches the database."""

from sqlalchemy import select

from app.core.store import Tx
from app.models.identity import TokenRevocation, User


class IdentityRepository:
    def find_user(self, tx: Tx, user_id: int) -> User | None:
        # The caller's session may already hold this row from before a permission change.
        return tx.session.get(User, user_id, populate_existing=True)

    def is_revoked(self, tx: Tx, token_id: str) -> bool:
        statement = select(TokenRevocation.token_id).where(TokenRevocation.token_id == token_id)
        return tx.session.scalar(statement) is not None
