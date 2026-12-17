"""HTTP behaviour of the auth dependencies, and the adapters other modules plug in."""

from dataclasses import FrozenInstanceError
from datetime import timedelta
from typing import Annotated
from unittest.mock import Mock

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from identity_support import SECRET, T0, account, change, revoke, tokens_for
from sqlalchemy import Engine, func, insert, select
from support import event_row

from app.auth.adapters import EventIdentity, EventPrincipal, RegistrationsIdentity
from app.auth.dependencies import (
    get_current_principal,
    get_event_identity,
    get_event_principal,
    get_identity_service,
    get_optional_event_principal,
    get_optional_principal,
)
from app.auth.principal import Principal
from app.auth.repository import IdentityRepository
from app.auth.service import IdentityService
from app.core.clock import FixedClock, get_clock
from app.core.config import get_security_settings
from app.core.database import build_session_factory, get_store
from app.core.errors import ForbiddenError, register_error_handlers
from app.core.store import SQLAlchemyStore
from app.core.tokens import InvalidTokenError
from app.main import create_app
from app.models import Event, Participation
from app.registrations.repository import RegistrationRepository
from app.registrations.router import current_principal, registration_service
from app.registrations.service import RegistrationService


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(T0)


@pytest.fixture
def overrides(engine: Engine, clock: FixedClock, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("JWT_SECRET", SECRET)
    get_security_settings.cache_clear()
    store = SQLAlchemyStore(build_session_factory(engine))
    yield {get_store: lambda: store, get_clock: lambda: clock}
    get_security_settings.cache_clear()


@pytest.fixture
def client(overrides):
    app = FastAPI()
    register_error_handlers(app)
    app.dependency_overrides.update(overrides)

    @app.get("/required")
    def required(principal: Annotated[Principal, Depends(get_current_principal)]) -> int:
        return principal.user_id

    @app.get("/optional")
    def optional(
        principal: Annotated[Principal | None, Depends(get_optional_principal)],
    ) -> int | None:
        return None if principal is None else principal.user_id

    @app.get("/event-caller")
    def event_caller(
        principal: Annotated[EventPrincipal, Depends(get_event_principal)],
    ) -> list[object]:
        return [principal.user_id, principal.student_id, principal.can_organize()]

    @app.get("/event-visitor")
    def event_visitor(
        principal: Annotated[EventPrincipal | None, Depends(get_optional_event_principal)],
    ) -> str | None:
        return None if principal is None else principal.student_id

    with TestClient(app) as test_client:
        yield test_client


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def signed_in(engine: Engine, clock: FixedClock):
    def make(**values):
        user_id = account(engine, **values)
        return user_id, tokens_for(clock).issue(user_id)

    return make


INVALID = {"error": {"code": "invalid_token", "message": "Invalid or expired token."}}
MISSING = {"error": {"code": "not_authenticated", "message": "Sign in to continue."}}
DISABLED = {"error": {"code": "account_disabled", "message": "This account is disabled."}}


def test_a_valid_token_identifies_the_caller(client, signed_in):
    user_id, issued = signed_in()

    assert client.get("/required", headers=bearer(issued.token)).json() == user_id


def test_the_scheme_is_case_insensitive(client, signed_in):
    user_id, issued = signed_in()
    headers = {"Authorization": f"bearer {issued.token}"}

    assert client.get("/required", headers=headers).json() == user_id


def test_TC_06_a_request_without_a_token_is_unauthenticated(client):
    response = client.get("/required")

    assert (response.status_code, response.json()) == (401, MISSING)


@pytest.mark.parametrize(
    "header", ["", "Bearer", "Bearer ", "Basic abc", "abc", "Bearer a b", "Bearer garbage"]
)
@pytest.mark.parametrize("path", ["/required", "/optional"])
def test_a_broken_authorization_header_is_rejected_even_when_sign_in_is_optional(
    client, path, header
):
    response = client.get(path, headers={"Authorization": header})

    assert (response.status_code, response.json()) == (401, INVALID)


def test_TC_79_an_expired_token_is_rejected(client, signed_in, clock):
    _, issued = signed_in()
    clock.advance(timedelta(hours=1))

    response = client.get("/required", headers=bearer(issued.token))

    assert (response.status_code, response.json()) == (401, INVALID)


def test_TC_05_a_revoked_token_is_rejected(client, engine, signed_in):
    _, issued = signed_in()
    revoke(engine, issued)

    response = client.get("/required", headers=bearer(issued.token))

    assert (response.status_code, response.json()) == (401, INVALID)


def test_TC_78_a_disabled_account_is_forbidden_on_the_next_request(client, engine, signed_in):
    user_id, issued = signed_in()
    assert client.get("/required", headers=bearer(issued.token)).status_code == 200

    change(engine, user_id, status="Disabled")
    response = client.get("/required", headers=bearer(issued.token))

    assert (response.status_code, response.json()) == (403, DISABLED)


def test_optional_authentication_allows_a_visitor(client, signed_in):
    user_id, issued = signed_in()

    assert client.get("/optional").json() is None
    assert client.get("/optional", headers=bearer(issued.token)).json() == user_id
    assert client.get("/event-visitor").json() is None


def test_TC_78_the_event_principal_follows_mssv_and_capability_changes(client, engine, signed_in):
    user_id, issued = signed_in(student=True, organizer_enabled=True)
    before = client.get("/event-caller", headers=bearer(issued.token)).json()
    assert before[1] is not None and before[2] is True

    change(engine, user_id, mssv=None, organizer_enabled=False)

    after = client.get("/event-caller", headers=bearer(issued.token))
    assert after.json() == [user_id, None, False]
    assert client.get("/event-visitor", headers=bearer(issued.token)).json() is None


def event_principal(user_id=1, organizer=False, admin=False) -> EventPrincipal:
    return EventPrincipal(user_id, "jti", T0, None, organizer, admin)


def test_event_identity_allows_current_capabilities():
    guard = get_event_identity()
    caller = event_principal(organizer=True, admin=True)

    guard.require_organizer(caller)
    guard.require_owner(caller, 1)
    guard.require_admin(caller)
    with pytest.raises(FrozenInstanceError):
        caller.admin_enabled = False


@pytest.mark.parametrize(
    "call",
    [
        lambda guard: guard.require_organizer(event_principal(admin=True)),
        lambda guard: guard.require_admin(event_principal(organizer=True)),
        lambda guard: guard.require_owner(event_principal(organizer=True), 2),
        lambda guard: guard.require_owner(event_principal(), 1),
    ],
)
def test_TC_06_event_identity_refuses_a_missing_capability(call):
    with pytest.raises(ForbiddenError):
        call(EventIdentity())


@pytest.mark.parametrize("principal", [object(), Mock(user_id=1, organizer_enabled=True)])
def test_adapters_refuse_a_principal_auth_did_not_create(principal):
    with pytest.raises(InvalidTokenError):
        EventIdentity().require_organizer(principal)
    with pytest.raises(InvalidTokenError):
        RegistrationsIdentity(Mock()).current_account(Mock(), principal)


@pytest.fixture
def registrations(overrides, clock):
    """The application's own routes with the two placeholders Registrations has to replace."""
    store = overrides[get_store]()
    identity = IdentityService(store, IdentityRepository(), tokens_for(clock), clock)
    service = RegistrationService(
        store, RegistrationRepository(), RegistrationsIdentity(identity), Mock(), Mock(), clock
    )
    app = create_app()
    app.dependency_overrides.update(overrides)
    app.dependency_overrides[get_identity_service] = lambda: identity
    app.dependency_overrides[current_principal] = get_current_principal
    app.dependency_overrides[registration_service] = lambda: service
    with TestClient(app) as test_client:
        yield test_client


def published_event(engine: Engine, owner: int) -> int:
    values = event_row(
        owner,
        status="Published",
        starts_at=T0 + timedelta(days=10),
        ends_at=T0 + timedelta(days=10, hours=2),
        cutoff_at=T0 + timedelta(days=7),
    )
    with engine.begin() as db:
        return int(db.execute(insert(Event).values(**values).returning(Event.id)).scalar_one())


@pytest.mark.parametrize(
    "values", [{"mssv": None}, {"status": "Disabled"}], ids=["mssv", "disabled"]
)
def test_TC_78_registrations_sees_the_account_change_on_the_next_request(
    registrations, engine, signed_in, values
):
    user_id, issued = signed_in(student=True)
    url = "/api/registrations/me"
    assert registrations.get(url, headers=bearer(issued.token)).status_code == 200

    change(engine, user_id, **values)

    assert registrations.get(url, headers=bearer(issued.token)).status_code == 403


def test_TC_87_a_former_organizer_cannot_read_the_roster(registrations, engine, signed_in):
    user_id, issued = signed_in(organizer_enabled=True)
    url = f"/api/registrations/events/{published_event(engine, user_id)}/registrants"
    assert registrations.get(url, headers=bearer(issued.token)).status_code == 200

    change(engine, user_id, organizer_enabled=False)

    assert registrations.get(url, headers=bearer(issued.token)).status_code == 403


def test_another_organizer_cannot_read_the_roster(registrations, engine, signed_in):
    owner, _ = signed_in(organizer_enabled=True)
    _, intruder = signed_in(organizer_enabled=True)
    url = f"/api/registrations/events/{published_event(engine, owner)}/registrants"

    response = registrations.get(url, headers=bearer(intruder.token))

    assert response.status_code == 403
    assert "example.com" not in response.text


def test_TC_05_a_revoked_token_cannot_register(registrations, engine, signed_in):
    owner, _ = signed_in(organizer_enabled=True)
    _, issued = signed_in(student=True)
    event_id = published_event(engine, owner)
    revoke(engine, issued)

    response = registrations.post(
        f"/api/registrations/events/{event_id}", headers=bearer(issued.token), json={}
    )

    assert response.status_code == 401
    with engine.connect() as db:
        count = select(func.count()).where(Participation.event_id == event_id)
        assert db.scalar(count) == 0


@pytest.mark.parametrize("path", ["/required", "/optional", "/event-caller", "/event-visitor"])
def test_openapi_declares_bearer_authentication(client, path):
    schema = client.get("/openapi.json").json()

    assert {"HTTPBearer": []} in schema["paths"][path]["get"]["security"]
