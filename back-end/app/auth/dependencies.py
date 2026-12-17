"""FastAPI dependencies for the signed-in caller (PA3 ADR-003)."""

from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPBearer

from app.auth.adapters import EventIdentity, EventPrincipal
from app.auth.principal import Principal
from app.auth.repository import IdentityRepository
from app.auth.service import IdentityService
from app.core.clock import Clock, get_clock
from app.core.database import get_store
from app.core.errors import UnauthorizedError
from app.core.store import SQLAlchemyStore
from app.core.tokens import InvalidTokenError, TokenService, get_token_service


def get_identity_service(
    store: Annotated[SQLAlchemyStore, Depends(get_store)],
    tokens: Annotated[TokenService, Depends(get_token_service)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> IdentityService:
    return IdentityService(store, IdentityRepository(), tokens, clock)


Identity = Annotated[IdentityService, Depends(get_identity_service)]
_bearer = HTTPBearer(auto_error=False)


def _authorization_header(
    request: Request, _: Annotated[object, Depends(_bearer)] = None
) -> str | None:
    """The raw header: HTTPBearer alone cannot tell "absent" from "not a Bearer token".

    It is declared only so that OpenAPI, and the Authorize button of /docs, know the scheme.
    """
    return request.headers.get("Authorization")


Authorization = Annotated[str | None, Depends(_authorization_header)]


def _principal(identity: IdentityService, header: str) -> Principal:
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token or " " in token:
        raise InvalidTokenError
    return identity.authenticate(token)


def get_optional_principal(identity: Identity, authorization: Authorization) -> Principal | None:
    """A visitor without the header is None; a header that does not verify is still a 401."""
    return None if authorization is None else _principal(identity, authorization)


def get_current_principal(identity: Identity, authorization: Authorization) -> Principal:
    if authorization is None:
        raise UnauthorizedError("Sign in to continue.", code="not_authenticated")
    return _principal(identity, authorization)


def _snapshot(identity: IdentityService, principal: Principal) -> EventPrincipal:
    account = identity.account(principal)
    return EventPrincipal(
        principal.user_id,
        principal.token_id,
        principal.expires_at,
        account.mssv,
        account.organizer_enabled,
        account.admin_enabled,
    )


def get_event_principal(
    principal: Annotated[Principal, Depends(get_current_principal)], identity: Identity
) -> EventPrincipal:
    return _snapshot(identity, principal)


def get_optional_event_principal(
    principal: Annotated[Principal | None, Depends(get_optional_principal)], identity: Identity
) -> EventPrincipal | None:
    return None if principal is None else _snapshot(identity, principal)


def get_event_identity() -> EventIdentity:
    return EventIdentity()
