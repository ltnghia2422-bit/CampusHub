"""Present IdentityService in the shapes Events and Registrations already declare."""

from dataclasses import dataclass

from app.auth.principal import Principal
from app.auth.service import IdentityService, forbidden
from app.core.store import Tx
from app.core.tokens import InvalidTokenError
from app.registrations.service import Account


@dataclass(frozen=True, slots=True)
class EventPrincipal(Principal):
    student_id: str | None
    organizer_enabled: bool
    admin_enabled: bool

    def can_organize(self) -> bool:
        return self.organizer_enabled


def _issued_by_auth[P: Principal](principal: object, kind: type[P]) -> P:
    """Fail closed: a caller object that did not come from this module proves nothing."""
    if not isinstance(principal, kind):
        raise InvalidTokenError
    return principal


class EventIdentity:
    """The guard `EventService` and `TagService` call without a transaction.

    It decides on the snapshot taken at the start of the request. Writes and state changes
    must call `IdentityService.require_*` inside their own transaction instead (#111).
    """

    def require_organizer(self, principal: object) -> None:
        if not _issued_by_auth(principal, EventPrincipal).organizer_enabled:
            raise forbidden()

    def require_owner(self, principal: object, owner_id: int) -> None:
        self.require_organizer(principal)
        if _issued_by_auth(principal, EventPrincipal).user_id != owner_id:
            raise forbidden()

    def require_admin(self, principal: object) -> None:
        if not _issued_by_auth(principal, EventPrincipal).admin_enabled:
            raise forbidden()


class RegistrationsIdentity:
    """`registrations.service.Identity`: it decides on status and MSSV itself."""

    def __init__(self, identity: IdentityService) -> None:
        self._identity = identity

    def current_account(self, tx: Tx, principal: object) -> Account:
        view = self._identity.get_account(tx, _issued_by_auth(principal, Principal))
        return Account(view.status, view.mssv, view.organizer_enabled)


class CancellationIdentity:
    """Check current ownership in the transaction holding the event lock."""

    def __init__(self, identity: IdentityService) -> None:
        self._identity = identity

    def require_owner(self, tx: Tx, principal: object, owner_id: int) -> None:
        self._identity.require_owner(tx, _issued_by_auth(principal, EventPrincipal), owner_id)
