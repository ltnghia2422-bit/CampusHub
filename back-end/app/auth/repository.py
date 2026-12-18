"""Database access for auth; the only layer of this module that touches the database."""

from sqlalchemy import insert, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.exc import IntegrityError

from app.auth.principal import Principal
from app.core.store import Tx
from app.models.identity import TokenRevocation, User

EMAIL_UNIQUE = "uq_users_email"


class EmailTakenError(Exception):
    """The email is already registered (the `uq_users_email` constraint)."""


class IdentityRepository:
    def find_user(self, tx: Tx, user_id: int) -> User | None:
        # The caller's session may already hold this row from before a permission change.
        return tx.session.get(User, user_id, populate_existing=True)

    def is_revoked(self, tx: Tx, token_id: str) -> bool:
        statement = select(TokenRevocation.token_id).where(TokenRevocation.token_id == token_id)
        return tx.session.scalar(statement) is not None

    def find_user_by_email(self, tx: Tx, email: str) -> User | None:
        return tx.session.scalar(select(User).where(User.email == email))

    def email_exists(self, tx: Tx, email: str) -> bool:
        return tx.session.scalar(select(User.id).where(User.email == email)) is not None

    def add_user(self, tx: Tx, email: str, full_name: str, password_hash: str) -> User:
        """Insert an Active account without MSSV or permissions.

        Raises EmailTakenError only for the unique-email constraint; the insert runs in a
        savepoint so the caller's transaction stays usable. Any other failure propagates.
        """
        statement = (
            insert(User)
            .values(email=email, full_name=full_name, password_hash=password_hash)
            .returning(User)
        )
        try:
            # A Core savepoint: the Session's own `begin_nested` would fire the store's
            # commit guard when it is released.
            with tx.session.connection().begin_nested():
                user = tx.session.execute(statement).scalar_one()
        except IntegrityError as error:
            diag = getattr(error.orig, "diag", None)
            if diag is not None and diag.constraint_name == EMAIL_UNIQUE:
                raise EmailTakenError from error
            raise
        return user

    def revoke(self, tx: Tx, principal: Principal) -> None:
        """Record the token as revoked until it would have expired; idempotent per token."""
        statement = (
            pg_insert(TokenRevocation)
            .values(
                token_id=principal.token_id,
                user_id=principal.user_id,
                expires_at=principal.expires_at,
            )
            .on_conflict_do_nothing(index_elements=[TokenRevocation.token_id])
        )
        tx.session.execute(statement)
