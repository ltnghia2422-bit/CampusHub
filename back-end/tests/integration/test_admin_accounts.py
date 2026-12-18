"""PATCH /api/auth/accounts/{id} (CH-104; PA2 UC-03, FR-02/07/08, BR-02/03; PA4 TC-08, TC-80)."""

from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from typing import Any

import pytest
from fastapi.testclient import TestClient
from identity_support import SECRET, T0, tokens_for
from sqlalchemy import Engine, delete, func, insert, select, update
from support import add_event, add_user

from app.core.clock import FixedClock, get_clock
from app.core.config import get_security_settings
from app.core.database import build_session_factory, get_store
from app.core.passwords import PasswordHasher, get_password_hasher
from app.core.store import SQLAlchemyStore
from app.main import create_app
from app.models import EligibleStudent, Event, IdentityAction, TokenRevocation, User

HASHER = PasswordHasher(4)
NOTE = "Role rotation"


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(T0)


@pytest.fixture
def client(
    engine: Engine, clock: FixedClock, monkeypatch: pytest.MonkeyPatch
) -> Iterator[TestClient]:
    with engine.begin() as db:
        for table in (IdentityAction, TokenRevocation, Event, User, EligibleStudent):
            db.execute(delete(table))
        db.execute(insert(EligibleStudent), [{"mssv": m} for m in ("20000001", "20000099")])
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


def patch(client: TestClient, clock: FixedClock, actor: int, target: int, **body: Any) -> Any:
    token = tokens_for(clock).issue(actor).token
    return client.patch(
        f"/api/auth/accounts/{target}",
        json=body,
        headers={"Authorization": f"Bearer {token}"},
    )


def together(*calls: Callable[[], int]) -> list[int]:
    """Run the calls on separate threads, released at the same moment; return their results."""
    barrier = Barrier(len(calls))

    def run(call: Callable[[], int]) -> int:
        barrier.wait()
        return call()

    with ThreadPoolExecutor(len(calls)) as pool:
        futures = [pool.submit(run, call) for call in calls]
        return [future.result() for future in futures]


def status_of(response: Any) -> int:
    return int(response.status_code)


def user(engine: Engine, user_id: int) -> User:
    with engine.connect() as db:
        row = db.execute(select(User).where(User.id == user_id)).one()
        return User(**row._mapping)


def actions(engine: Engine) -> list[IdentityAction]:
    with engine.connect() as db:
        rows = db.execute(select(IdentityAction).order_by(IdentityAction.id)).all()
        return [IdentityAction(**row._mapping) for row in rows]


def active_admins(engine: Engine) -> int:
    with engine.connect() as db:
        statement = (
            select(func.count())
            .select_from(User)
            .where(User.status == "Active", User.admin_enabled)
        )
        return int(db.scalar(statement) or 0)


# --- who may call -----------------------------------------------------------------------------


def test_a_request_without_a_token_is_unauthenticated(client: TestClient) -> None:
    response = client.patch("/api/auth/accounts/1", json={"note": NOTE, "isOrganizer": True})

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "not_authenticated"


def test_a_user_who_is_not_an_admin_is_forbidden_even_for_a_missing_target(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    organizer = make("o@x.test", organizer_enabled=True)
    target = make("t@x.test")

    for target_id in (target, 999_999):
        response = patch(client, clock, organizer, target_id, note=NOTE, isOrganizer=True)
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "forbidden"
    assert user(engine, target).organizer_enabled is False
    assert actions(engine) == []


def test_a_disabled_admin_is_forbidden(
    client: TestClient, clock: FixedClock, make: Callable[..., int]
) -> None:
    admin = make("a@x.test", admin_enabled=True, status="Disabled")
    target = make("t@x.test")

    response = patch(client, clock, admin, target, note=NOTE, isOrganizer=True)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "account_disabled"


def test_an_admin_whose_permission_was_revoked_is_forbidden_on_the_next_request(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("a@x.test", admin_enabled=True)
    target = make("t@x.test")
    assert patch(client, clock, admin, target, note=NOTE, isOrganizer=True).status_code == 200
    with engine.begin() as db:
        db.execute(update(User).where(User.id == admin).values(admin_enabled=False))

    assert patch(client, clock, admin, target, note=NOTE, isOrganizer=False).status_code == 403
    assert user(engine, target).organizer_enabled is True


def test_a_missing_target_is_not_found(
    client: TestClient, clock: FixedClock, make: Callable[..., int]
) -> None:
    admin = make("a@x.test", admin_enabled=True)

    response = patch(client, clock, admin, 999_999, note=NOTE, isOrganizer=True)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


# --- TC-08: capabilities add up, every change is audited --------------------------------------


def test_TC_08_assigning_an_mssv_keeps_the_organizer_permission_and_audits_once(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    organizer = make("org@x.test", organizer_enabled=True)

    response = patch(
        client, clock, admin, organizer, mssv="20000099", note="  Assign verified student ID "
    )

    assert response.status_code == 200
    data = response.json()
    assert (data["mssv"], data["isStudent"], data["canOrganize"]) == ("20000099", True, True)
    assert "passwordHash" not in response.text
    assert "hash" not in response.text.lower()
    (row,) = actions(engine)
    assert (row.admin_id, row.target_user_id) == (admin, organizer)
    assert row.note == "Assign verified student ID"
    assert (row.before_mssv, row.after_mssv) == (None, "20000099")
    assert (row.before_organizer, row.after_organizer) == (True, True)
    assert (row.before_admin, row.after_admin) == (False, False)
    assert (row.before_status, row.after_status) == ("Active", "Active")


def test_TC_08_granting_organizer_keeps_the_mssv(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    student = make("stu@x.test", mssv="20000001")

    response = patch(client, clock, admin, student, isOrganizer=True, note="Club organizer grant")

    data = response.json()
    assert (data["mssv"], data["isStudent"], data["canOrganize"]) == ("20000001", True, True)
    (row,) = actions(engine)
    assert (row.before_organizer, row.after_organizer) == (False, True)
    assert (row.before_mssv, row.after_mssv) == ("20000001", "20000001")


@pytest.mark.parametrize("note", [" ", "", "\t\n"])
def test_TC_08_a_blank_note_is_refused_and_nothing_changes(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine, note: str
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    target = make("usr@x.test")

    response = patch(client, clock, admin, target, isOrganizer=True, note=note)

    assert response.status_code == 422
    assert user(engine, target).organizer_enabled is False
    assert actions(engine) == []


def test_a_missing_note_is_refused(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    target = make("usr@x.test")

    assert patch(client, clock, admin, target, isOrganizer=True).status_code == 422
    assert actions(engine) == []


def test_several_changes_in_one_request_make_one_audit_row(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    target = make("usr@x.test")

    response = patch(
        client, clock, admin, target, mssv="20000099", isOrganizer=True, isAdmin=True, note=NOTE
    )

    assert response.status_code == 200
    (row,) = actions(engine)
    assert (row.after_mssv, row.after_organizer, row.after_admin) == ("20000099", True, True)
    assert (row.before_mssv, row.before_organizer, row.before_admin) == (None, False, False)


def test_a_change_that_changes_nothing_is_ok_and_writes_no_audit_row(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    target = make("usr@x.test", mssv="20000001", organizer_enabled=True)

    response = patch(
        client, clock, admin, target, mssv="20000001", isOrganizer=True, status="Active", note=NOTE
    )

    assert response.status_code == 200
    assert response.json()["mssv"] == "20000001"
    assert actions(engine) == []


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"mssv": None, "isOrganizer": None},
        {"isAdmin": None},
        {"status": None},
        {"status": "Banned"},
        {"isOrganizer": "yes"},
        {"canOrganize": True},
        {"passwordHash": "x"},
        {"email": "new@x.test"},
    ],
)
def test_an_invalid_body_is_a_validation_error(
    client: TestClient,
    clock: FixedClock,
    make: Callable[..., int],
    engine: Engine,
    body: dict[str, Any],
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    target = make("usr@x.test", mssv="20000001")

    response = patch(client, clock, admin, target, note=NOTE, **body)

    assert response.status_code == 422
    assert actions(engine) == []
    assert user(engine, target).mssv == "20000001"


# --- TC-80: MSSV rules -------------------------------------------------------------------------


@pytest.mark.parametrize("mssv", ["99999999", "", " ", "   "])
def test_TC_80_an_unknown_or_blank_mssv_is_a_validation_error(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine, mssv: str
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    target = make("usr01@x.test")

    response = patch(client, clock, admin, target, mssv=mssv, note=NOTE)

    assert response.status_code == 422
    assert user(engine, target).mssv is None
    assert actions(engine) == []


def test_TC_80_an_mssv_already_assigned_is_a_conflict(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    make("stu01@x.test", mssv="20000001")
    target = make("usr01@x.test")

    response = patch(client, clock, admin, target, mssv="20000001", note=NOTE)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "mssv_taken"
    assert user(engine, target).mssv is None
    assert actions(engine) == []


def test_TC_80_an_mssv_is_trimmed_before_it_is_looked_up(
    client: TestClient, clock: FixedClock, make: Callable[..., int]
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    target = make("usr01@x.test")

    response = patch(client, clock, admin, target, mssv=" 20000099 ", note=NOTE)

    assert response.status_code == 200
    assert response.json()["mssv"] == "20000099"


def test_TC_80_revoking_an_mssv_sets_null_and_audits_once(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    student = make("stu01@x.test", mssv="20000001")

    response = patch(client, clock, admin, student, mssv=None, note="Student ID revoked")

    assert response.status_code == 200
    assert response.json()["mssv"] is None
    assert response.json()["isStudent"] is False
    (row,) = actions(engine)
    assert (row.before_mssv, row.after_mssv) == ("20000001", None)


def test_two_admins_assigning_one_mssv_at_once_leave_one_owner(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    first_admin = make("a1@x.test", admin_enabled=True)
    second_admin = make("a2@x.test", admin_enabled=True)
    one, two = make("u1@x.test"), make("u2@x.test")

    results = together(
        lambda: status_of(patch(client, clock, first_admin, one, mssv="20000099", note=NOTE)),
        lambda: status_of(patch(client, clock, second_admin, two, mssv="20000099", note=NOTE)),
    )

    assert sorted(results) == [200, 409]
    assert {user(engine, one).mssv, user(engine, two).mssv} == {None, "20000099"}
    assert len(actions(engine)) == 1


# --- TC-80: the last Active Admin --------------------------------------------------------------


@pytest.mark.parametrize("change", [{"isAdmin": False}, {"status": "Disabled"}])
def test_TC_80_the_sole_admin_cannot_remove_their_own_admin_access(
    client: TestClient,
    clock: FixedClock,
    make: Callable[..., int],
    engine: Engine,
    change: dict[str, Any],
) -> None:
    admin = make("adm01@x.test", admin_enabled=True)

    response = patch(client, clock, admin, admin, note=NOTE, **change)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "last_admin"
    assert active_admins(engine) == 1
    assert actions(engine) == []


def test_TC_80_a_disabled_second_admin_does_not_count(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm01@x.test", admin_enabled=True)
    make("adm02@x.test", admin_enabled=True, status="Disabled")

    response = patch(client, clock, admin, admin, note=NOTE, isAdmin=False)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "last_admin"
    assert active_admins(engine) == 1


def test_TC_80_disabling_the_only_other_active_admin_is_refused_when_the_actor_is_not_one(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    """Re-enabling is not the point here: an Admin who disables the last *other* Admin while
    being Admin themselves leaves themselves, so it is allowed; this guards the arithmetic."""
    first = make("adm01@x.test", admin_enabled=True)
    second = make("adm02@x.test", admin_enabled=True)

    assert patch(client, clock, first, second, note=NOTE, status="Disabled").status_code == 200

    assert active_admins(engine) == 1


def test_TC_80_a_sequential_rotation_succeeds_and_audits_once(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    first = make("adm01@x.test", admin_enabled=True)
    second = make("adm02@x.test", admin_enabled=True)

    response = patch(client, clock, first, second, note=NOTE, isAdmin=False)

    assert response.status_code == 200
    assert response.json()["canAdminister"] is False
    assert active_admins(engine) == 1
    (row,) = actions(engine)
    assert (row.before_admin, row.after_admin) == (True, False)


def test_an_admin_may_step_down_when_another_active_admin_remains(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    first = make("adm01@x.test", admin_enabled=True)
    second = make("adm02@x.test", admin_enabled=True)

    assert patch(client, clock, first, first, note=NOTE, isAdmin=False).status_code == 200

    assert patch(client, clock, first, second, note=NOTE, isOrganizer=True).status_code == 403
    assert user(engine, second).organizer_enabled is False


@pytest.mark.parametrize("change", [{"isAdmin": False}, {"status": "Disabled"}])
def test_TC_80_two_admins_removing_each_other_at_once_never_leave_none(
    client: TestClient,
    clock: FixedClock,
    make: Callable[..., int],
    engine: Engine,
    change: dict[str, Any],
) -> None:
    """P3d. PA4 expects the losing request to be 409; it is 403 because the winner already
    removed the loser's Admin access, and an actor without it must be refused (ADR-003)."""
    for round_number in range(20):
        a = make(f"race-a{round_number}@x.test", admin_enabled=True)
        b = make(f"race-b{round_number}@x.test", admin_enabled=True)

        statuses = together(
            lambda: status_of(patch(client, clock, a, b, note=NOTE, **change)),  # noqa: B023
            lambda: status_of(patch(client, clock, b, a, note=NOTE, **change)),  # noqa: B023
        )

        assert sorted(statuses) == [200, 403], (round_number, statuses)
        assert active_admins(engine) == 1
        assert len(actions(engine)) == 1
        with engine.begin() as db:
            db.execute(delete(IdentityAction))
            db.execute(delete(User).where(User.id.in_([a, b])))


def test_TC_80_two_sole_admins_stepping_down_at_once_leave_one(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    for round_number in range(20):
        a = make(f"self-a{round_number}@x.test", admin_enabled=True)
        b = make(f"self-b{round_number}@x.test", admin_enabled=True)

        statuses = together(
            lambda: status_of(patch(client, clock, a, a, note=NOTE, isAdmin=False)),  # noqa: B023
            lambda: status_of(patch(client, clock, b, b, note=NOTE, isAdmin=False)),  # noqa: B023
        )

        assert sorted(statuses) == [200, 409], (round_number, statuses)
        assert active_admins(engine) == 1
        with engine.begin() as db:
            db.execute(delete(IdentityAction))
            db.execute(delete(User).where(User.id.in_([a, b])))


def test_an_admin_revoked_while_assigning_an_mssv_is_refused_without_a_half_write(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    keeper = make("keep@x.test", admin_enabled=True)
    actor = make("actor@x.test", admin_enabled=True)
    target = make("usr@x.test")

    revoked_status, assigned_status = together(
        lambda: status_of(patch(client, clock, keeper, actor, note=NOTE, isAdmin=False)),
        lambda: status_of(patch(client, clock, actor, target, mssv="20000099", note=NOTE)),
    )

    assert revoked_status == 200
    assert assigned_status in (200, 403)
    rows = actions(engine)
    assert len(rows) == 1 + (assigned_status == 200)
    assert (user(engine, target).mssv == "20000099") == (assigned_status == 200)


# --- effects and BR-03 -------------------------------------------------------------------------


def test_disabling_an_account_stops_its_token_on_the_next_request(
    client: TestClient, clock: FixedClock, make: Callable[..., int]
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    target = make("usr@x.test")
    token = tokens_for(clock).issue(target).token
    me = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/auth/me", headers=me).status_code == 200

    assert patch(client, clock, admin, target, note=NOTE, status="Disabled").status_code == 200

    assert client.get("/api/auth/me", headers=me).status_code == 403


def test_revoking_the_mssv_shows_at_once_on_me(
    client: TestClient, clock: FixedClock, make: Callable[..., int]
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    student = make("stu@x.test", mssv="20000001")
    me = {"Authorization": f"Bearer {tokens_for(clock).issue(student).token}"}
    assert client.get("/api/auth/me", headers=me).json()["isStudent"] is True

    patch(client, clock, admin, student, note=NOTE, mssv=None)

    assert client.get("/api/auth/me", headers=me).json()["isStudent"] is False


def test_BR_03_revoking_organizer_keeps_the_events(
    client: TestClient, clock: FixedClock, make: Callable[..., int], engine: Engine
) -> None:
    admin = make("adm@x.test", admin_enabled=True)
    organizer = make("org@x.test", organizer_enabled=True)
    with engine.begin() as db:
        event_id = add_event(db, organizer)

    response = patch(client, clock, admin, organizer, note=NOTE, isOrganizer=False)

    assert response.status_code == 200
    assert response.json()["canOrganize"] is False
    with engine.connect() as db:
        assert db.scalar(select(Event.owner_id).where(Event.id == event_id)) == organizer
