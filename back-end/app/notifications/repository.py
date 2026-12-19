"""Database access for notifications; the only layer of this module that touches the database."""

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.core.store import Tx
from app.models.participation import NoticeKind, Notification, NotificationMessage


class NotificationRepository:
    """SQLAlchemy persistence for notification messages and deliveries.

    All operations execute on the caller's ``Tx.session`` and never commit or roll back.
    """

    def find_message_by_outcome_key(self, tx: Tx, outcome_key: str) -> NotificationMessage | None:
        statement = select(NotificationMessage).where(
            NotificationMessage.outcome_key == outcome_key
        )
        return tx.session.scalar(statement)

    def insert_message_if_absent(
        self,
        tx: Tx,
        *,
        outcome_key: str,
        kind: NoticeKind,
        event_id: int | None,
        sender_id: int | None,
        subject: str,
        body: str,
    ) -> NotificationMessage:
        """Insert a message if its ``outcome_key`` does not exist, then return the stored row."""
        statement = (
            pg_insert(NotificationMessage)
            .values(
                outcome_key=outcome_key,
                kind=kind.value,
                event_id=event_id,
                sender_id=sender_id,
                subject=subject,
                body=body,
            )
            .on_conflict_do_nothing(index_elements=[NotificationMessage.outcome_key])
            .returning(NotificationMessage)
        )
        inserted = tx.session.scalars(statement).one_or_none()
        if inserted is not None:
            return inserted
        stored = self.find_message_by_outcome_key(tx, outcome_key)
        if stored is None:
            raise RuntimeError(f"Notification message missing after insert: {outcome_key}")
        return stored

    def insert_recipients_ignore_duplicates(
        self,
        tx: Tx,
        message_id: int,
        recipient_ids: set[int],
    ) -> int:
        """Insert recipient delivery rows, ignoring duplicates for the same message."""
        if not recipient_ids:
            return 0
        rows = [{"message_id": message_id, "recipient_id": uid} for uid in sorted(recipient_ids)]
        statement = (
            pg_insert(Notification)
            .values(rows)
            .on_conflict_do_nothing(
                index_elements=[Notification.message_id, Notification.recipient_id]
            )
            .returning(Notification.id)
        )
        inserted = tx.session.execute(statement).scalars().all()
        return len(inserted)
