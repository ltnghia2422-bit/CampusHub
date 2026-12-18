"""Organizer requests (CH-105; PA2 UC-03, FR-07/08, BR-02/03; PA4 TC-07)."""

from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from typing import Any

import pytest
from fastapi.testclient import TestClient
from identity_support import SECRET, T0, tokens_for
from sqlalchemy import Engine, delete, func, select, update
from support import add_event, add_user

from app.auth.repository import IdentityRepository
from app.core.clock import FixedClock, get_clock
from app.core.config import get_security_settings
from app.core.database import build_session_factory, get_store
from app.core.passwords import PasswordHasher, get_password_hasher
from app.core.store import SQLAlchemyStore
from app.main import create_app
from app.models import (
    Event,
    IdentityAction,
    OrganizerRequest,
    TokenRevocation,
    User,
)

HASHER = PasswordHasher(4)
URL = "/api/auth/organizer-requests"
NOTE = "Verified club officer"


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(T0)


@pytest.fixture
def client(
    engine: Engine, clock: FixedClock, monkeypatch: pytest.MonkeyPatch
) -> Iterator[TestClient]:
    with engine.begin() as db:
        for table in (IdentityAction, OrganizerRequest, TokenRevocation, Event, User):
            db.execute(delete(table))
    monkeypatch.setenv("JWT_SECRET", SECRET)
    get_security_settings.cache_clear()
    store = SQLAlchemyStore(build_session_factory(engine))
    app = create_app()
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_password_hasher] = lambda: HASHER
    yield TestClient(app, raise_server_exceptions=False)
    get_security_settings.cache_clear()


@pytest.fixture
def make(engine: Engine) -> Callable[..., int]:
    def create(email: str, **values: Any) -> int:
        with engine.begin() as db:
            return add_user(db, email, **values)

    return create


def call(
    client: TestClient, clock: FixedClock, method: str, path: str, actor: int, **body: Any
) -> Any:
    token = tokens_for(clock).issue(actor).token
    return client.request(
        method, path, json=body or None, headers={"Authorization": f"Bearer {token}"}
    )


def submit(client: TestClient, clock: FixedClock, actor: int, **body: Any) -> Any:
    return call(client, clock, "POST", URL, actor, **body)


def decide(client: TestClient, clock: FixedClock, admin: int, request_id: int, **body: Any) -> Any:
    return call(client, clock, "POST", f"{URL}/{request_id}/decision", admin, **body)


def together(*calls: Callable[[], int]) -> list[int]:
    barrier = Barrier(len(calls))

    def run(call_: Callable[[], int]) -> int:
        barrier.wait()
        return call_()

    with ThreadPoolExecutor(len(calls)) as pool:
        futures = [pool.submit(run, c) for c in calls]
        return [future.result() for future in futures]


def code(response: Any) -> int:
    return int(response.status_code)


def requests(engine: Engine) -> list[OrganizerRequest]:
    with engine.connect() as db:
        rows = db.execute(select(OrganizerRequest).order_by(OrganizerRequest.id)).all()
        return [OrganizerRequest(**row._mapping) for row in rows]


def actions(engine: Engine) -> list[IdentityAction]:
    with engine.connect() as db:
        rows = db.execute(select(IdentityAction)).all()
        return [IdentityAction(**row._mapping) for row in rows]


def organizer_enabled(engine: Engine, user_id: int) -> bool:
    with engine.connect() as db:
        return bool(db.scalar(select(User.organizer_enabled).where(User.id == user_id)))


# --- submitting a request (F5) -----------------------------------------------------------------


def test_TC_07_a_user_submits_a_request_and_it_is_pending(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    user = make("usr01@x.test")

    response = submit(client, clock, user, note="  Club lead ")

    assert response.status_code == 201
    data = response.json()
    assert (data["status"], data["note"]) == ("Pending", "Club lead")
    assert data["submittedAt"] == "2030-01-10T09:00:00+07:00"
    assert "decisionNote" not in data or data["decisionNote"] is None
    (row,) = requests(engine)
    assert (row.id, row.applicant_id, row.status) == (data["id"], user, "Pending")


def test_a_request_may_have_no_note(
    client: TestClient, clock: FixedClock, make: Callable[..., int]
) -> None:
    user = make("usr01@x.test")

    for body in ({}, {"note": None}):
        assert submit(client, clock, user, **body).status_code in (200, 201)


@pytest.mark.parametrize("body", [{"note": "  "}, {"note": 5}, {"status": "Approved"}, {"x": 1}])
def test_an_invalid_submission_is_a_validation_error(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine, body: Any
) -> None:
    user = make("usr01@x.test")

    assert submit(client, clock, user, **body).status_code == 422
    assert requests(engine) == []


def test_TC_07_repeating_while_pending_returns_the_same_request(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    user = make("usr01@x.test")
    first = submit(client, clock, user, note="Club lead")

    second = submit(client, clock, user, note="Another note")

    assert (first.status_code, second.status_code) == (201, 200)
    assert second.json()["id"] == first.json()["id"]
    assert second.json()["note"] == "Club lead"
    assert len(requests(engine)) == 1


def test_a_user_who_is_already_an_organizer_cannot_ask_again(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    user = make("org@x.test", organizer_enabled=True)

    response = submit(client, clock, user)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "already_organizer"
    assert requests(engine) == []


def test_a_request_needs_a_signed_in_active_user(
    client: TestClient, clock: FixedClock, make: Callable[..., int]
) -> None:
    disabled = make("dis@x.test", status="Disabled")

    assert client.post(URL, json={}).status_code == 401
    refused = submit(client, clock, disabled)
    assert refused.status_code == 403
    assert refused.json()["error"]["code"] == "account_disabled"


def test_after_a_rejection_the_user_may_ask_again(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    user = make("usr01@x.test")
    first = submit(client, clock, user).json()["id"]
    assert (
        decide(client, clock, admin, first, approve=False, note="Not enough detail").status_code
        == 200
    )

    again = submit(client, clock, user)

    assert again.status_code == 201
    assert again.json()["id"] != first
    assert [row.status for row in requests(engine)] == ["Rejected", "Pending"]


def test_after_an_approval_and_a_later_revocation_the_user_may_ask_again(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    user = make("usr01@x.test")
    first = submit(client, clock, user).json()["id"]
    decide(client, clock, admin, first, approve=True, note=NOTE)
    with engine.begin() as db:
        db.execute(update(User).where(User.id == user).values(organizer_enabled=False))

    assert submit(client, clock, user).status_code == 201


def test_two_simultaneous_submissions_make_one_request_and_never_fail(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    for round_number in range(10):
        user = make(f"race{round_number}@x.test")

        results = together(
            lambda: code(submit(client, clock, user)),  # noqa: B023
            lambda: code(submit(client, clock, user)),  # noqa: B023
        )

        assert sorted(results) == [200, 201], (round_number, results)
        with engine.connect() as db:
            pending = db.scalar(
                select(func.count())
                .select_from(OrganizerRequest)
                .where(OrganizerRequest.applicant_id == user, OrganizerRequest.status == "Pending")
            )
        assert pending == 1


def test_the_unique_index_is_the_fallback_when_the_pending_lookup_misses(
    client: TestClient,
    clock: FixedClock,
    make: Callable[..., int],
    engine: Engine,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The window between the lookup and the insert: the insert hits `uq_..._pending` and the
    service answers with the request that won, not with an error."""
    user = make("usr01@x.test")
    first = submit(client, clock, user).json()["id"]
    real = IdentityRepository.find_pending_request
    calls = {"n": 0}

    def miss_once(self: IdentityRepository, tx: Any, applicant_id: int) -> Any:
        calls["n"] += 1
        return None if calls["n"] == 1 else real(self, tx, applicant_id)

    monkeypatch.setattr(IdentityRepository, "find_pending_request", miss_once)

    response = submit(client, clock, user)

    assert (response.status_code, response.json()["id"]) == (200, first)
    assert len(requests(engine)) == 1


# --- deciding a request (F10) ------------------------------------------------------------------


def test_TC_07_an_approval_grants_organizer_and_audits_once(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    user = make("usr01@x.test")
    request_id = submit(client, clock, user, note="Club lead").json()["id"]
    clock.advance(timedelta(minutes=5))

    response = decide(client, clock, admin, request_id, approve=True, note=f"  {NOTE} ")

    assert response.status_code == 200
    data = response.json()
    assert (data["status"], data["decisionNote"]) == ("Approved", NOTE)
    assert data["decidedAt"] == "2030-01-10T09:05:00+07:00"
    assert data["decidedBy"] == {"id": admin, "fullName": "A"}
    assert (data["applicant"]["id"], data["applicant"]["canOrganize"]) == (user, True)
    assert "passwordHash" not in response.text
    assert organizer_enabled(engine, user)
    (row,) = actions(engine)
    assert (row.admin_id, row.target_user_id, row.note) == (admin, user, NOTE)
    assert (row.before_organizer, row.after_organizer) == (False, True)
    assert (row.before_admin, row.after_admin, row.before_mssv, row.after_mssv) == (
        False,
        False,
        None,
        None,
    )
    (stored,) = requests(engine)
    assert (stored.status, stored.decided_by, stored.decision_note) == ("Approved", admin, NOTE)


def test_TC_07_a_rejection_records_the_decision_and_changes_no_permission(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    user = make("usr02@x.test")
    request_id = submit(client, clock, user).json()["id"]

    response = decide(client, clock, admin, request_id, approve=False, note="Insufficient details")

    assert response.status_code == 200
    assert response.json()["status"] == "Rejected"
    assert not organizer_enabled(engine, user)
    assert actions(engine) == []
    (stored,) = requests(engine)
    assert (stored.status, stored.decision_note) == ("Rejected", "Insufficient details")


@pytest.mark.parametrize("approve", [True, False])
@pytest.mark.parametrize("note", [" ", "", "\n"])
def test_TC_07_a_blank_note_is_refused_for_both_decisions(
    client: TestClient,
    clock: FixedClock,
    make: Callable[..., int],
    engine: Engine,
    approve: bool,
    note: str,
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    user = make("usr@x.test")
    request_id = submit(client, clock, user).json()["id"]

    response = decide(client, clock, admin, request_id, approve=approve, note=note)

    assert response.status_code == 422
    assert [row.status for row in requests(engine)] == ["Pending"]
    assert actions(engine) == []
    assert not organizer_enabled(engine, user)


@pytest.mark.parametrize(
    "body", [{"note": NOTE}, {"approve": True}, {"approve": "yes", "note": NOTE}]
)
def test_a_decision_needs_both_fields(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine, body: Any
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    request_id = submit(client, clock, make("usr@x.test")).json()["id"]

    assert decide(client, clock, admin, request_id, **body).status_code == 422
    assert [row.status for row in requests(engine)] == ["Pending"]


def test_TC_07_a_request_is_decided_once(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    user = make("usr01@x.test")
    request_id = submit(client, clock, user).json()["id"]
    assert decide(client, clock, admin, request_id, approve=True, note=NOTE).status_code == 200

    second = decide(client, clock, admin, request_id, approve=False, note="Changed my mind")

    assert second.status_code == 409
    assert second.json()["error"]["code"] == "already_decided"
    assert [row.status for row in requests(engine)] == ["Approved"]
    assert organizer_enabled(engine, user)
    assert len(actions(engine)) == 1


def test_only_an_admin_decides(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    organizer = make("org@x.test", organizer_enabled=True)
    user = make("usr@x.test")
    request_id = submit(client, clock, user).json()["id"]

    refused = decide(client, clock, organizer, request_id, approve=True, note=NOTE)
    anonymous = client.post(f"{URL}/{request_id}/decision", json={"approve": True, "note": NOTE})

    assert refused.status_code == 403
    assert anonymous.status_code == 401
    assert [row.status for row in requests(engine)] == ["Pending"]


def test_an_unknown_request_is_not_found_for_an_admin_and_forbidden_for_others(
    client: TestClient, clock: FixedClock, make: Callable[..., int]
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    user = make("usr@x.test")

    assert decide(client, clock, admin, 999_999, approve=True, note=NOTE).status_code == 404
    assert decide(client, clock, user, 999_999, approve=True, note=NOTE).status_code == 403


def test_an_admin_revoked_before_deciding_is_refused(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    request_id = submit(client, clock, make("usr@x.test")).json()["id"]
    with engine.begin() as db:
        db.execute(update(User).where(User.id == admin).values(admin_enabled=False))

    assert decide(client, clock, admin, request_id, approve=True, note=NOTE).status_code == 403
    assert [row.status for row in requests(engine)] == ["Pending"]
    assert actions(engine) == []


def test_two_admins_deciding_one_request_at_once_leave_one_decision(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    first = make("a1@x.test", admin_enabled=True)
    second = make("a2@x.test", admin_enabled=True)
    for round_number in range(10):
        user = make(f"u{round_number}@x.test")
        request_id = submit(client, clock, user).json()["id"]

        results = together(
            lambda: code(decide(client, clock, first, request_id, approve=True, note=NOTE)),  # noqa: B023
            lambda: code(decide(client, clock, second, request_id, approve=False, note=NOTE)),  # noqa: B023
        )

        assert sorted(results) == [200, 409], (round_number, results)
        (row,) = [r for r in requests(engine) if r.id == request_id]
        approved = row.status == "Approved"
        assert organizer_enabled(engine, user) == approved
        assert len([a for a in actions(engine) if a.target_user_id == user]) == int(approved)


def test_deciding_and_submitting_at_once_never_deadlock(
    client: TestClient, clock: FixedClock, make: Callable[..., int]
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    for round_number in range(15):
        user = make(f"u{round_number}@x.test")
        request_id = submit(client, clock, user).json()["id"]

        results = together(
            lambda: code(decide(client, clock, admin, request_id, approve=True, note=NOTE)),  # noqa: B023
            lambda: code(submit(client, clock, user)),  # noqa: B023
        )

        assert all(status < 500 for status in results), (round_number, results)


def test_BR_03_revoking_organizer_later_keeps_the_events(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    user = make("usr@x.test")
    request_id = submit(client, clock, user).json()["id"]
    decide(client, clock, admin, request_id, approve=True, note=NOTE)
    with engine.begin() as db:
        event_id = add_event(db, user)

    response = call(
        client, clock, "PATCH", f"/api/auth/accounts/{user}", admin, isOrganizer=False, note="Left"
    )

    assert response.status_code == 200
    with engine.connect() as db:
        assert db.scalar(select(Event.id).where(Event.id == event_id)) == event_id
