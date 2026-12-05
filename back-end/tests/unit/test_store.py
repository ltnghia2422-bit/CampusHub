"""Transaction rules, without a database: a Session with no pending work needs no connection."""

from unittest.mock import Mock

import pytest
from sqlalchemy.orm import Session, sessionmaker

from app.core.store import CommitOutsideStoreError, SQLAlchemyStore, Tx, transaction


def test_success_commits_once_and_does_not_roll_back() -> None:
    store = Mock()

    with transaction(store) as tx:
        pass

    store.commit.assert_called_once_with(tx)
    store.rollback.assert_not_called()


def test_error_in_block_rolls_back_and_propagates() -> None:
    store = Mock()

    with pytest.raises(ValueError, match="boom"), transaction(store):
        raise ValueError("boom")

    store.commit.assert_not_called()
    store.rollback.assert_called_once_with(store.begin.return_value)


def test_failed_commit_rolls_back() -> None:
    store = Mock()
    store.commit.side_effect = RuntimeError("commit failed")

    with pytest.raises(RuntimeError), transaction(store):
        pass

    store.rollback.assert_called_once()


def test_store_may_commit() -> None:
    store = SQLAlchemyStore(sessionmaker(class_=Session))

    with transaction(store) as tx:
        assert isinstance(tx, Tx)
        assert tx.session.in_transaction()

    assert not tx.session.in_transaction()


def test_commit_from_a_service_or_repository_is_rejected() -> None:
    store = SQLAlchemyStore(sessionmaker(class_=Session))

    with pytest.raises(CommitOutsideStoreError), transaction(store) as tx:
        tx.session.commit()
