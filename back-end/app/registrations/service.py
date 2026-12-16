"""Registration, release and participant views (UC-10 through UC-13)."""

from collections.abc import Collection
from dataclasses import dataclass
from datetime import timedelta
from typing import Protocol

from app.core.clock import APP_TIMEZONE, Clock
from app.core.errors import AppError, ForbiddenError, NotFoundError
from app.core.store import TransactionalStore, Tx, transaction
from app.models.events import Event, EventStatus
from app.models.identity import AccountStatus
from app.models.participation import NoticeKind, Participation
from app.models.participation import ParticipationStatus as Status
from app.notifications.service import NoticeData
from app.registrations.repository import RegistrationRepository
from app.registrations.schemas import (
    HistoryChange,
    MyRegistrations,
    ParticipationOutcome,
    ParticipationView,
    RosterItem,
    RosterSummary,
    RosterView,
)


class Principal(Protocol):
    @property
    def user_id(self) -> int: ...


@dataclass(frozen=True)
class Account:
    status: AccountStatus
    mssv: str | None
    organizer_enabled: bool = False


class Identity(Protocol):
    def current_account(self, tx: Tx, principal: Principal) -> Account: ...


class Notifications(Protocol):
    def record_outcome(
        self, tx: Tx, outcome_key: str, recipients: Collection[int], notice: NoticeData
    ) -> None: ...


def _notice(event: Event, kind: NoticeKind) -> NoticeData:
    """Only N1, N2 and pending-full outcomes belong to Registrations (#99)."""
    if kind == NoticeKind.N1:
        start = event.starts_at.astimezone(APP_TIMEZONE).isoformat(sep=" ", timespec="minutes")
        subject = f"Registration confirmed: {event.title}"
        body = f"You are registered for '{event.title}' starting at {start[:-6]} (UTC{start[-6:]})."
    elif kind == NoticeKind.N2:
        subject = f"Registration cancelled: {event.title}"
        body = f"Your registration for '{event.title}' was cancelled."
    elif kind == NoticeKind.PENDING_FULL_FAILURE:
        subject = "Registration unsuccessful"
        body = "Registration unsuccessful — Event full"
    else:
        raise ValueError(f"Unsupported registration notice: {kind.value}")
    return NoticeData(kind, subject, body, event.id)


class Release(Protocol):
    def process_due(self, tx: Tx, event_id: int) -> None:
        """Process pending requests in FIFO order under the caller's event lock."""
        ...


class NotificationsUnavailable(AppError):
    status_code = 503
    code = "service_unavailable"


class RegistrationError(Exception):
    """A refused request. The store rolls back any open transaction."""


def _outcome(pair: Participation, remaining: int) -> ParticipationOutcome:
    return ParticipationOutcome(
        event_id=pair.event_id,
        status=Status(pair.status),
        cycle_no=pair.cycle_no,
        requested_at=pair.requested_at.astimezone(APP_TIMEZONE),
        changed_at=pair.changed_at.astimezone(APP_TIMEZONE),
        remaining_seats=remaining,
    )


@dataclass(frozen=True)
class RegistrationService:
    store: TransactionalStore[Tx]
    repo: RegistrationRepository
    identity: Identity
    notifications: Notifications | None
    release: Release | None
    clock: Clock

    def _require_notifications(self) -> Notifications:
        # A pending request can commit before release. Check before starting either write.
        if self.notifications is None:
            raise NotificationsUnavailable("Registration notifications unavailable")
        return self.notifications

    def _published(self, tx: Tx, event_id: int) -> Event:
        event = self.repo.lock_event(tx, event_id)
        if event is not None and event.status == EventStatus.CANCELLED:
            raise RegistrationError("Event Cancelled")
        if event is None or event.status != EventStatus.PUBLISHED:
            raise RegistrationError("Event unavailable")
        return event

    def request_participation(self, principal: Principal, event_id: int) -> ParticipationOutcome:
        notifications = self._require_notifications()
        with transaction(self.store) as tx:
            event = self._published(tx, event_id)
            account = self.identity.current_account(tx, principal)
            if account.status != AccountStatus.ACTIVE:
                raise RegistrationError("Inactive account")
            now = self.clock.now()
            pair = self.repo.current(tx, event_id, principal.user_id)
            remaining = event.capacity - self.repo.registered(tx, event_id)
            if pair is not None and pair.status in (Status.REGISTERED, Status.PENDING_CONFIRMATION):
                return _outcome(pair, remaining)
            if now >= event.cutoff_at:
                raise RegistrationError("Registration Closed")
            if remaining <= 0:
                raise RegistrationError("Event Full")
            if pair is not None and pair.status not in (
                Status.CANCELLED_BY_USER,
                Status.REJECTED_FULL,
            ):
                raise RegistrationError("Event unavailable")
            status = Status.REGISTERED if account.mssv else Status.PENDING_CONFIRMATION
            pair, change_no = self.repo.accept(tx, event_id, principal.user_id, pair, status, now)
            if status == Status.REGISTERED:
                notifications.record_outcome(
                    tx,
                    outcome_key=f"participation:{pair.id}:{pair.cycle_no}:{change_no}:N1",
                    recipients={principal.user_id},
                    notice=_notice(event, NoticeKind.N1),
                )
                return _outcome(pair, remaining - 1)
            result = _outcome(pair, remaining)
            due = now >= event.starts_at - timedelta(hours=72)

        if not due:
            return result
        # #101: commit the pending request before attempting recovery-safe release.
        with transaction(self.store) as tx:
            event = self._published(tx, event_id)
            if self.release is None:
                self._process_locked(tx, event)
            else:
                self.release.process_due(tx, event_id)
            current = self.repo.current(tx, event_id, principal.user_id)
            if current is None:
                raise RuntimeError("Missing participation after release")
            return _outcome(current, event.capacity - self.repo.registered(tx, event_id))

    def registrants(
        self,
        principal: Principal,
        event_id: int,
        *,
        q: str = "",
        status: Status | None = None,
        page: int = 1,
    ) -> RosterView:
        size = 10
        with transaction(self.store) as tx:
            event = self.repo.roster_event(tx, event_id)
            account = self.identity.current_account(tx, principal)
            if account.status != AccountStatus.ACTIVE or not account.organizer_enabled:
                raise ForbiddenError("Organizer required")
            if event is None:
                raise NotFoundError("Event unavailable")
            if event.owner_id != principal.user_id:
                raise ForbiddenError("Event owner required")
            counts = self.repo.roster_counts(tx, event_id)
            total, rows = self.repo.roster_page(
                tx, event_id, q.strip(), status, (page - 1) * size, size
            )
            items = [
                RosterItem(
                    full_name=u.full_name,
                    mssv=u.mssv,
                    email=u.email,
                    requested_at=p.requested_at.astimezone(APP_TIMEZONE),
                    changed_at=p.changed_at.astimezone(APP_TIMEZONE),
                    status=Status(p.status),
                )
                for p, u in rows
            ]
            summary = RosterSummary(
                capacity=event.capacity,
                registered=counts.get(Status.REGISTERED, 0),
                pending=counts.get(Status.PENDING_CONFIRMATION, 0),
                cancelled_by_user=counts.get(Status.CANCELLED_BY_USER, 0),
                cancelled_by_organizer=counts.get(Status.CANCELLED_BY_ORGANIZER, 0),
                rejected_full=counts.get(Status.REJECTED_FULL, 0),
            )
            return RosterView(items=items, page=page, page_size=size, total=total, summary=summary)

    def my_registrations(self, principal: Principal, *, page: int = 1) -> MyRegistrations:
        size = 10
        with transaction(self.store) as tx:
            account = self.identity.current_account(tx, principal)
            if account.status != AccountStatus.ACTIVE or not account.mssv:
                raise ForbiddenError("Active student account required")
            total, rows = self.repo.history_page(tx, principal.user_id, (page - 1) * size, size)
            items = []
            for pair, event, changes in rows:
                history = [
                    HistoryChange(
                        cycle_no=c.cycle_no,
                        change_no=c.change_no,
                        from_status=Status(c.from_status) if c.from_status else None,
                        to_status=Status(c.to_status),
                        occurred_at=c.occurred_at.astimezone(APP_TIMEZONE),
                    )
                    for c in changes
                ]
                items.append(
                    ParticipationView(
                        event_id=event.id,
                        title=event.title,
                        event_status=event.status,
                        location=event.location,
                        starts_at=event.starts_at.astimezone(APP_TIMEZONE),
                        ends_at=event.ends_at.astimezone(APP_TIMEZONE),
                        cancellation_reason=event.cancellation_reason,
                        cancelled_at=event.cancelled_at.astimezone(APP_TIMEZONE)
                        if event.cancelled_at
                        else None,
                        cycle_no=pair.cycle_no,
                        status=Status(pair.status),
                        requested_at=pair.requested_at.astimezone(APP_TIMEZONE),
                        changed_at=pair.changed_at.astimezone(APP_TIMEZONE),
                        history=history,
                    )
                )
            return MyRegistrations(items=items, total=total, page=page, page_size=size)

    def cancel_for_event(self, tx: Tx, event_id: int) -> list[int]:
        """Events sets cancellation fields first in the same Tx, then sends N4 to returned IDs."""
        event = self.repo.lock_event(tx, event_id)
        if event is None or event.status != EventStatus.CANCELLED or event.cancelled_at is None:
            raise RegistrationError("Expected a cancelled event in the caller transaction")
        pairs = self.repo.active_pairs(tx, event_id)
        for pair in pairs:
            self.repo.transition(tx, pair, Status.CANCELLED_BY_ORGANIZER, event.cancelled_at)
        return [pair.user_id for pair in pairs]

    def cancel_participation(
        self, principal: Principal, event_id: int, expected_cycle: int
    ) -> ParticipationOutcome:
        """SD-02: withdrawal remains possible until a pending request is decided."""
        notifications = self._require_notifications()
        with transaction(self.store) as tx:
            event = self._published(tx, event_id)
            if self.identity.current_account(tx, principal).status != AccountStatus.ACTIVE:
                raise RegistrationError("Inactive account")
            pair = self.repo.current(tx, event_id, principal.user_id)
            if pair is None:
                raise RegistrationError("Participation unavailable")
            if pair.cycle_no != expected_cycle:
                raise RegistrationError("Stale cycle")
            if pair.status == Status.CANCELLED_BY_USER:
                return _outcome(pair, event.capacity - self.repo.registered(tx, event_id))
            now = self.clock.now()
            if pair.status == Status.REGISTERED:
                if now >= event.cutoff_at:
                    raise RegistrationError("Registration Closed")
            elif pair.status != Status.PENDING_CONFIRMATION:
                raise RegistrationError("Participation unavailable")
            change = self.repo.transition(tx, pair, Status.CANCELLED_BY_USER, now)
            notifications.record_outcome(
                tx,
                outcome_key=f"participation:{pair.id}:{pair.cycle_no}:{change}:N2",
                recipients={principal.user_id},
                notice=_notice(event, NoticeKind.N2),
            )
            return _outcome(pair, event.capacity - self.repo.registered(tx, event_id))

    def process_due(self, event_id: int) -> list[ParticipationOutcome]:
        with transaction(self.store) as tx:
            event = self.repo.lock_event(tx, event_id)
            if event is None or event.status != EventStatus.PUBLISHED:
                return []
            return self._process_locked(tx, event)

    def _process_locked(self, tx: Tx, event: Event) -> list[ParticipationOutcome]:
        notifications = self._require_notifications()
        now = self.clock.now()
        if now < event.starts_at - timedelta(hours=72):
            return []
        remaining = event.capacity - self.repo.registered(tx, event.id)
        results = []
        for pair in self.repo.pending(tx, event.id):
            if remaining > 0:
                status = Status.REGISTERED
                kind = NoticeKind.N1
                remaining -= 1
            else:
                status = Status.REJECTED_FULL
                kind = NoticeKind.PENDING_FULL_FAILURE
            change = self.repo.transition(tx, pair, status, now)
            notifications.record_outcome(
                tx,
                outcome_key=f"participation:{pair.id}:{pair.cycle_no}:{change}:{kind.value}",
                recipients={pair.user_id},
                notice=_notice(event, kind),
            )
            results.append(_outcome(pair, remaining))
        return results


@dataclass(frozen=True)
class PriorityReleaseTask:
    service: RegistrationService

    def tick(self) -> int:
        # Discovery is advisory. Only the per-event transaction may allocate seats.
        with transaction(self.service.store) as tx:
            latest = self.service.clock.now() + timedelta(hours=72)
            events = self.service.repo.due_events(tx, latest)
        return sum(len(self.service.process_due(event_id)) for event_id in events)
