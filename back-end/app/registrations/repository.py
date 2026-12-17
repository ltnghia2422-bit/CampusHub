"""Participation queries and writes under the caller transaction."""

from datetime import datetime

from sqlalchemy import func, select

from app.core.store import Tx
from app.models.events import Event, EventStatus
from app.models.identity import User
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
        current.attended_at = None
        current.attended_by = None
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

    def roster_event(self, tx: Tx, event_id: int) -> Event | None:
        # Keep ownership, capacity and current-pair counts consistent across the page.
        stmt = select(Event).where(Event.id == event_id).with_for_update(read=True)
        return tx.session.scalar(stmt.execution_options(populate_existing=True))

    def roster_counts(self, tx: Tx, event_id: int) -> dict[str, int]:
        stmt = (
            select(Participation.status, func.count())
            .where(Participation.event_id == event_id)
            .group_by(Participation.status)
        )
        return {state: count for state, count in tx.session.execute(stmt)}

    def attendance_totals(self, tx: Tx, event_id: int) -> tuple[int, int]:
        stmt = select(func.count(Participation.id), func.count(Participation.attended_at)).where(
            Participation.event_id == event_id,
            Participation.status == ParticipationStatus.REGISTERED,
        )
        registered, attended = tx.session.execute(stmt).one()
        return registered, attended

    def roster_page(
        self,
        tx: Tx,
        event_id: int,
        q: str,
        status: ParticipationStatus | None,
        offset: int,
        limit: int,
        *,
        attended: bool | None = None,
    ) -> tuple[int, list[tuple[Participation, User]]]:
        stmt = (
            select(Participation, User)
            .join(User, User.id == Participation.user_id)
            .where(Participation.event_id == event_id)
        )
        if attended is not None:
            stmt = stmt.where(
                Participation.status == ParticipationStatus.REGISTERED,
                Participation.attended_at.is_not(None)
                if attended
                else Participation.attended_at.is_(None),
            )
        if q:
            stmt = stmt.where((User.full_name == q) | (User.mssv == q))
        if status is not None:
            stmt = stmt.where(Participation.status == status)
        total = tx.session.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
        if offset >= total:
            return total, []
        page = (
            stmt.order_by(Participation.requested_at.desc(), Participation.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return total, [(pair, user) for pair, user in tx.session.execute(page)]

    def history_page(
        self, tx: Tx, user_id: int, offset: int, limit: int
    ) -> tuple[int, list[tuple[Participation, Event, list[ParticipationChange]]]]:
        scope = Participation.user_id == user_id
        total = tx.session.execute(
            select(func.count()).select_from(Participation).where(scope)
        ).scalar_one()
        if offset >= total:
            return total, []
        # Page current pairs before joining history. A new cycle never splits a pair across pages.
        order = (Participation.changed_at.desc(), Participation.id.desc())
        page = select(Participation.id).where(scope).order_by(*order).offset(offset).limit(limit)
        stmt = (
            select(Participation, Event, ParticipationChange)
            .join(Event, Event.id == Participation.event_id)
            .outerjoin(
                ParticipationChange, ParticipationChange.participation_id == Participation.id
            )
            .where(scope, Participation.id.in_(page))
            .order_by(*order, ParticipationChange.change_no)
        )
        result: dict[int, tuple[Participation, Event, list[ParticipationChange]]] = {}
        for pair, event, change in tx.session.execute(stmt):
            row = result.setdefault(pair.id, (pair, event, []))
            if change is not None:
                row[2].append(change)
        return total, list(result.values())

    def organizer_totals(
        self, tx: Tx, owner_id: int, event_id: int | None = None
    ) -> tuple[dict[str, int], int, dict[str, int], int | None]:
        # FR-55 ships independently of the optional FR-56 schema.
        attendance = getattr(Participation, "attended_at", None)
        scope = Event.owner_id == owner_id
        if event_id is not None:
            scope = scope & (Event.id == event_id)
        # Aggregate before joining so a full event contributes its capacity just once.
        per_event = (
            select(
                Participation.event_id,
                Participation.status,
                func.count().label("amount"),
                func.count(attendance).label("present"),
            )
            .join(Event, Event.id == Participation.event_id)
            .where(scope)
            .group_by(Participation.event_id, Participation.status)
            .subquery()
        )
        stmt = (
            select(
                Event.id,
                Event.status,
                Event.capacity,
                per_event.c.status,
                per_event.c.amount,
                per_event.c.present,
            )
            .outerjoin(per_event, per_event.c.event_id == Event.id)
            .where(scope)
        )
        events = {state.value: 0 for state in EventStatus}
        seen: set[int] = set()
        states: dict[str, int] = {}
        capacity = 0
        present = 0
        for key, status, size, state, amount, marked in tx.session.execute(stmt):
            if state == ParticipationStatus.REGISTERED:
                present += marked
            if key not in seen:
                capacity += size
                seen.add(key)
                events[status] += 1
            if state is not None:
                states[state] = states.get(state, 0) + amount
        return events, capacity, states, present if attendance is not None else None
