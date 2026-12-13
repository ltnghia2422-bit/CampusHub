"""UC-10 data access. The caller holds the event lock until store commit."""

from datetime import datetime

from sqlalchemy import func, select

from app.core.store import Tx
from app.models.events import Event, EventStatus
from app.models.participation import Participation, ParticipationChange, ParticipationStatus


class RegistrationRepository:
    def lock_event(self, tx: Tx, event_id: int) -> Event | None:
        stmt = select(Event).where(Event.id == event_id).with_for_update()
        return tx.session.scalar(stmt.execution_options(populate_existing=True))

    def current(self, tx: Tx, event_id: int, user_id: int) -> Participation | None:
        stmt = select(Participation).where(
            Participation.event_id == event_id, Participation.user_id == user_id
        )
        return tx.session.scalar(stmt.execution_options(populate_existing=True))

    def registered(self, tx: Tx, event_id: int) -> int:
        stmt = (
            select(func.count())
            .select_from(Participation)
            .where(
                Participation.event_id == event_id,
                Participation.status == ParticipationStatus.REGISTERED,
            )
        )
        return tx.session.execute(stmt).scalar_one()

    def accept(
        self,
        tx: Tx,
        event_id: int,
        user_id: int,
        current: Participation | None,
        status: ParticipationStatus,
        now: datetime,
    ) -> tuple[Participation, int]:
        previous = None
        if current is None:
            current = Participation(user_id=user_id, event_id=event_id, cycle_no=1)
            tx.session.add(current)
        else:
            previous = current.status
            current.cycle_no += 1
        current.requested_at = now
        return current, self._write(tx, current, previous, status, now)

    def active_pairs(self, tx: Tx, event_id: int) -> list[Participation]:
        stmt = (
            select(Participation)
            .where(
                Participation.event_id == event_id,
                Participation.status.in_(
                    [ParticipationStatus.REGISTERED, ParticipationStatus.PENDING_CONFIRMATION]
                ),
            )
            .order_by(Participation.id)
            .execution_options(populate_existing=True)
        )
        return list(tx.session.scalars(stmt))

    def transition(
        self, tx: Tx, current: Participation, status: ParticipationStatus, now: datetime
    ) -> int:
        return self._write(tx, current, current.status, status, now)

    def _write(
        self,
        tx: Tx,
        current: Participation,
        previous: str | None,
        status: ParticipationStatus,
        now: datetime,
    ) -> int:
        change_no = 1
        if previous is not None:
            last = select(func.max(ParticipationChange.change_no)).where(
                ParticipationChange.participation_id == current.id
            )
            change_no = tx.session.execute(last).scalar_one() + 1
        current.status = status
        current.changed_at = now
        tx.session.flush()
        tx.session.add(
            ParticipationChange(
                participation_id=current.id,
                cycle_no=current.cycle_no,
                change_no=change_no,
                from_status=previous,
                to_status=status,
                occurred_at=now,
            )
        )
        tx.session.flush()
        return change_no

    def due_events(self, tx: Tx, latest_start: datetime) -> list[int]:
        queued = (
            select(Participation.id)
            .where(
                Participation.event_id == Event.id,
                Participation.status == ParticipationStatus.PENDING_CONFIRMATION,
            )
            .exists()
        )
        stmt = (
            select(Event.id)
            .where(Event.status == EventStatus.PUBLISHED, Event.starts_at <= latest_start, queued)
            .order_by(Event.starts_at, Event.id)
        )
        return list(tx.session.scalars(stmt))

    def pending(self, tx: Tx, event_id: int) -> list[Participation]:
        stmt = (
            select(Participation)
            .where(
                Participation.event_id == event_id,
                Participation.status == ParticipationStatus.PENDING_CONFIRMATION,
            )
            .order_by(Participation.requested_at, Participation.id)
            .execution_options(populate_existing=True)
        )
        return list(tx.session.scalars(stmt))
