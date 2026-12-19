"""Database access for notifications; the only layer of this module that touches the database."""

from datetime import datetime

from sqlalchemy import delete, func, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.core.store import Tx
from app.models.events import Event
from app.models.identity import AccountStatus, User
from app.models.participation import (
    Follow,
    NoticeKind,
    Notification,
    NotificationMessage,
    Participation,
    ParticipationStatus,
)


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

    def inbox_page(
        self,
        tx: Tx,
        recipient_id: int,
        *,
        offset: int,
        limit: int,
    ) -> tuple[list[tuple[Notification, NotificationMessage]], int, int]:
        """Return newest-first inbox items, total count, and unread count for one user."""
        total = int(
            tx.session.scalar(
                select(func.count())
                .select_from(Notification)
                .where(Notification.recipient_id == recipient_id)
            )
            or 0
        )
        unread = int(
            tx.session.scalar(
                select(func.count())
                .select_from(Notification)
                .where(
                    Notification.recipient_id == recipient_id,
                    Notification.read_at.is_(None),
                )
            )
            or 0
        )
        statement = (
            select(Notification, NotificationMessage)
            .join(NotificationMessage, Notification.message_id == NotificationMessage.id)
            .where(Notification.recipient_id == recipient_id)
            .order_by(Notification.id.desc())
            .offset(offset)
            .limit(limit)
        )
        rows = [(row[0], row[1]) for row in tx.session.execute(statement).all()]
        return rows, total, unread

    def mark_read_for_recipient(
        self,
        tx: Tx,
        notification_id: int,
        recipient_id: int,
        read_at: datetime,
    ) -> tuple[Notification, NotificationMessage] | None:
        """Atomically set ``read_at`` if still NULL, then return the delivery and message."""
        update_stmt = (
            update(Notification)
            .where(
                Notification.id == notification_id,
                Notification.recipient_id == recipient_id,
                Notification.read_at.is_(None),
            )
            .values(read_at=read_at)
        )
        tx.session.execute(update_stmt)
        statement = (
            select(Notification, NotificationMessage)
            .join(NotificationMessage, Notification.message_id == NotificationMessage.id)
            .where(
                Notification.id == notification_id,
                Notification.recipient_id == recipient_id,
            )
            .execution_options(populate_existing=True)
        )
        row = tx.session.execute(statement).one_or_none()
        if row is None:
            return None
        return (row[0], row[1])

    def mark_all_read(self, tx: Tx, recipient_id: int, read_at: datetime) -> int:
        statement = (
            update(Notification)
            .where(
                Notification.recipient_id == recipient_id,
                Notification.read_at.is_(None),
            )
            .values(read_at=read_at)
            .returning(Notification.id)
        )
        updated = tx.session.execute(statement).scalars().all()
        tx.session.flush()
        return len(updated)

    def lock_event(self, tx: Tx, event_id: int) -> Event | None:
        statement = select(Event).where(Event.id == event_id).with_for_update()
        return tx.session.scalar(statement)

    def registered_participant_ids(self, tx: Tx, event_id: int) -> set[int]:
        statement = select(Participation.user_id).where(
            Participation.event_id == event_id,
            Participation.status == ParticipationStatus.REGISTERED.value,
        )
        return set(tx.session.scalars(statement).all())

    def active_user_ids(self, tx: Tx) -> set[int]:
        statement = select(User.id).where(User.status == AccountStatus.ACTIVE.value)
        return set(tx.session.scalars(statement).all())

    def find_user(self, tx: Tx, user_id: int) -> User | None:
        return tx.session.get(User, user_id)

    def add_follow_if_absent(
        self,
        tx: Tx,
        follower_id: int,
        organizer_id: int,
        created_at: datetime,
    ) -> None:
        statement = (
            pg_insert(Follow)
            .values(
                follower_id=follower_id,
                organizer_id=organizer_id,
                created_at=created_at,
            )
            .on_conflict_do_nothing(index_elements=[Follow.follower_id, Follow.organizer_id])
        )
        tx.session.execute(statement)
        tx.session.flush()

    def remove_follow(self, tx: Tx, follower_id: int, organizer_id: int) -> None:
        statement = delete(Follow).where(
            Follow.follower_id == follower_id,
            Follow.organizer_id == organizer_id,
        )
        tx.session.execute(statement)
        tx.session.flush()

    def list_following(self, tx: Tx, follower_id: int) -> list[tuple[User, datetime]]:
        statement = (
            select(User, Follow.created_at)
            .join(Follow, Follow.organizer_id == User.id)
            .where(Follow.follower_id == follower_id)
            .order_by(Follow.created_at.desc(), User.id.asc())
        )
        return [(row[0], row[1]) for row in tx.session.execute(statement).all()]

    def eligible_follower_ids(self, tx: Tx, organizer_id: int) -> set[int]:
        """Return Active followers with a verified MSSV for first-publish N7 (BR-16)."""
        statement = (
            select(Follow.follower_id)
            .join(User, User.id == Follow.follower_id)
            .where(
                Follow.organizer_id == organizer_id,
                User.status == AccountStatus.ACTIVE.value,
                User.mssv.is_not(None),
            )
        )
        return set(tx.session.scalars(statement).all())
