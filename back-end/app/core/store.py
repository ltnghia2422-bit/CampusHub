"""Shared transaction boundary (PA3 §4.2, ADR-002, ADR-004).

Only the store commits. A service opens one `transaction` per write operation and passes
the `Tx` to repositories and collaborating services, which reuse it and never commit.
Domain operations of TransactionalStore (snapshots, saves, notices) are added by the
issues that introduce their tables.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Protocol

from sqlalchemy import event
from sqlalchemy.orm import Session, sessionmaker

_COMMIT_ALLOWED = "campushub.commit_allowed"


class CommitOutsideStoreError(RuntimeError):
    """Raised when code other than the store tries to commit a unit of work."""


@dataclass(frozen=True)
class Tx:
    """One open unit of work. Repositories query through `session`."""

    session: Session


class TransactionalStore[TxT](Protocol):
    def begin(self) -> TxT: ...

    def commit(self, tx: TxT) -> None: ...

    def rollback(self, tx: TxT) -> None: ...


def _reject_foreign_commit(session: Session) -> None:
    if not session.info.get(_COMMIT_ALLOWED):
        raise CommitOutsideStoreError("Only TransactionalStore.commit may commit")


class SQLAlchemyStore:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def begin(self) -> Tx:
        session = self._session_factory()
        event.listen(session, "before_commit", _reject_foreign_commit)
        session.begin()
        return Tx(session)

    def commit(self, tx: Tx) -> None:
        tx.session.info[_COMMIT_ALLOWED] = True
        try:
            tx.session.commit()
        finally:
            tx.session.info[_COMMIT_ALLOWED] = False
        tx.session.close()

    def rollback(self, tx: Tx) -> None:
        tx.session.rollback()
        tx.session.close()


@contextmanager
def transaction[TxT](store: TransactionalStore[TxT]) -> Iterator[TxT]:
    """Commit when the block succeeds; roll back on any failure, including the commit's."""
    tx = store.begin()
    try:
        yield tx
        store.commit(tx)
    except BaseException:
        store.rollback(tx)
        raise
