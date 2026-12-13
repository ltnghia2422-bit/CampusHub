"""UC-10 data access. The caller holds the event lock until store commit."""

from datetime import datetime

from sqlalchemy import func, select

from app.core.store import Tx
from app.models.events import Event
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
        change_no = 1
        if current is None:
            current = Participation(user_id=user_id, event_id=event_id, cycle_no=1)
            tx.session.add(current)
        else:
            previous = current.status
            last = select(func.max(ParticipationChange.change_no)).where(
                ParticipationChange.participation_id == current.id
            )
            change_no = tx.session.execute(last).scalar_one() + 1
            current.cycle_no += 1
        current.status = status
        current.requested_at = now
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
        return current, change_no
