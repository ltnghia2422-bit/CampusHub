# ruff: noqa: S106 (a fake hash value)
"""Admin lists (CH-106; PA2 UC-19, FR-50/51, FR-02/07/08; PA4 TC-50, TC-51)."""

from collections.abc import Callable, Iterator
from datetime import timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from identity_support import SECRET, T0, tokens_for
from sqlalchemy import Engine, delete, func, insert, select
from support import add_user

from app.core.clock import FixedClock, get_clock
from app.core.config import get_security_settings
from app.core.database import build_session_factory, get_store
from app.core.passwords import PasswordHasher, get_password_hasher
from app.core.store import SQLAlchemyStore
from app.main import create_app
from app.models import (
    EligibleStudent,
    IdentityAction,
    OrganizerRequest,
    TokenRevocation,
    User,
)

HASHER = PasswordHasher(4)
ACCOUNTS = "/api/auth/accounts"
STUDENTS = "/api/auth/eligible-students"
REQUESTS = "/api/auth/organizer-requests"


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(T0)


@pytest.fixture
def client(
    engine: Engine, clock: FixedClock, monkeypatch: pytest.MonkeyPatch
) -> Iterator[TestClient]:
    with engine.begin() as db:
        for table in (IdentityAction, OrganizerRequest, TokenRevocation, User, EligibleStudent):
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


@pytest.fixture
def admin(make: Callable[..., int]) -> int:
    return make("admin@x.test", full_name="Root Admin", admin_enabled=True)


def get(client: TestClient, clock: FixedClock, actor: int, path: str, **params: Any) -> Any:
    token = tokens_for(clock).issue(actor).token
    return client.get(path, params=params, headers={"Authorization": f"Bearer {token}"})


def emails(response: Any) -> list[str]:
    return [item["email"] for item in response.json()["items"]]


def eligible(engine: Engine, *mssv: str) -> None:
    with engine.begin() as db:
        db.execute(insert(EligibleStudent), [{"mssv": value} for value in mssv])


# --- every list is for Admins only -------------------------------------------------------------


@pytest.mark.parametrize("path", [ACCOUNTS, STUDENTS, REQUESTS])
def test_a_list_needs_a_signed_in_admin(
    client: TestClient, clock: FixedClock, make: Callable[..., int], path: str
) -> None:
    organizer = make("org@x.test", organizer_enabled=True)
    disabled_admin = make("dis@x.test", admin_enabled=True, status="Disabled")

    assert client.get(path).status_code == 401
    forbidden = get(client, clock, organizer, path)
    assert (forbidden.status_code, forbidden.json()["error"]["code"]) == (403, "forbidden")
    assert get(client, clock, disabled_admin, path).status_code == 403


@pytest.mark.parametrize("path", [ACCOUNTS, STUDENTS, REQUESTS])
@pytest.mark.parametrize(
    "params", [{"page": 0}, {"page": -1}, {"page": "x"}, {"pageSize": 5}, {"x": 1}]
)
def test_a_bad_page_or_an_unknown_parameter_is_a_validation_error(
    client: TestClient, clock: FixedClock, admin: int, path: str, params: dict[str, Any]
) -> None:
    response = get(client, clock, admin, path, **params)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


# --- accounts (F6) -----------------------------------------------------------------------------


def test_TC_50_accounts_come_ten_to_a_page_in_id_order(
    client: TestClient, clock: FixedClock, admin: int, make: Callable[..., int]
) -> None:
    ids = [admin, *[make(f"u{n:02d}@x.test") for n in range(24)]]

    pages = [get(client, clock, admin, ACCOUNTS, page=n).json() for n in (1, 2, 3, 4)]

    assert [len(p["items"]) for p in pages] == [10, 10, 5, 0]
    assert all(p["total"] == 25 and p["pageSize"] == 10 for p in pages)
    assert [p["page"] for p in pages] == [1, 2, 3, 4]
    assert [item["id"] for p in pages for item in p["items"]] == ids


def test_accounts_default_to_page_one(client: TestClient, clock: FixedClock, admin: int) -> None:
    assert get(client, clock, admin, ACCOUNTS).json()["page"] == 1


def test_an_account_is_shown_without_secrets(
    client: TestClient, clock: FixedClock, admin: int, make: Callable[..., int]
) -> None:
    make("stu@x.test", full_name="Stu", mssv=None, password_hash="SECRET-HASH-VALUE")

    response = get(client, clock, admin, ACCOUNTS)

    assert "SECRET-HASH-VALUE" not in response.text
    assert "passwordHash" not in response.text
    first = response.json()["items"][0]
    assert set(first) == {
        "id",
        "email",
        "fullName",
        "status",
        "mssv",
        "isStudent",
        "canOrganize",
        "canAdminister",
    }


def test_TC_51_search_matches_name_email_or_mssv_ignoring_case(
    client: TestClient, clock: FixedClock, admin: int, make: Callable[..., int], engine: Engine
) -> None:
    eligible(engine, "20000001")
    make("alice@demo.test", full_name="Alice Nguyen")
    make("bob@demo.test", full_name="Bob Tran", mssv="20000001")

    assert emails(get(client, clock, admin, ACCOUNTS, q="ALICE")) == ["alice@demo.test"]
    assert emails(get(client, clock, admin, ACCOUNTS, q="tran")) == ["bob@demo.test"]
    assert emails(get(client, clock, admin, ACCOUNTS, q="0000001")) == ["bob@demo.test"]
    assert emails(get(client, clock, admin, ACCOUNTS, q="@DEMO.test")) == [
        "alice@demo.test",
        "bob@demo.test",
    ]


def test_TC_51_search_wildcards_are_literal(
    client: TestClient, clock: FixedClock, admin: int, make: Callable[..., int]
) -> None:
    make("plain@x.test", full_name="Plain")
    make("odd@x.test", full_name="100%_done\\x")

    for query in ("%", "_", "\\", "%_", "100%_"):
        assert emails(get(client, clock, admin, ACCOUNTS, q=query)) == ["odd@x.test"], query
    assert get(client, clock, admin, ACCOUNTS, q="%%").json()["items"] == []


def test_a_blank_search_is_ignored_and_no_match_is_an_empty_page(
    client: TestClient, clock: FixedClock, admin: int
) -> None:
    assert get(client, clock, admin, ACCOUNTS, q="   ").json()["total"] == 1

    empty = get(client, clock, admin, ACCOUNTS, q="nobody-has-this")

    assert empty.status_code == 200
    assert empty.json() == {"items": [], "page": 1, "pageSize": 10, "total": 0}


def test_accounts_filter_by_status_and_by_capability(
    client: TestClient, clock: FixedClock, admin: int, make: Callable[..., int], engine: Engine
) -> None:
    eligible(engine, "20000001", "20000002")
    make("stu@x.test", mssv="20000001")
    make("org@x.test", organizer_enabled=True)
    make("both@x.test", mssv="20000002", organizer_enabled=True, status="Disabled")

    def only(**params: Any) -> list[str]:
        return emails(get(client, clock, admin, ACCOUNTS, **params))

    assert only(status="Disabled") == ["both@x.test"]
    assert only(status="Active") == ["admin@x.test", "stu@x.test", "org@x.test"]
    assert only(capability="student") == ["stu@x.test", "both@x.test"]
    assert only(capability="organizer") == ["org@x.test", "both@x.test"]
    assert only(capability="admin") == ["admin@x.test"]
    assert only(capability="student", status="Active") == ["stu@x.test"]
    assert only(capability="organizer", q="BOTH") == ["both@x.test"]


@pytest.mark.parametrize("params", [{"status": "Banned"}, {"capability": "root"}, {"status": ""}])
def test_an_unknown_filter_value_is_a_validation_error(
    client: TestClient, clock: FixedClock, admin: int, params: dict[str, Any]
) -> None:
    assert get(client, clock, admin, ACCOUNTS, **params).status_code == 422


# --- eligible students (F7) --------------------------------------------------------------------


def test_only_unassigned_mssv_are_listed_with_their_school_email(
    client: TestClient, clock: FixedClock, admin: int, make: Callable[..., int], engine: Engine
) -> None:
    eligible(engine, "20000003", "20000001", "20000002")
    make("stu@x.test", mssv="20000002")

    body = get(client, clock, admin, STUDENTS).json()

    assert body["items"] == [
        {"mssv": "20000001", "schoolEmail": "20000001@hcmus.edu.vn"},
        {"mssv": "20000003", "schoolEmail": "20000003@hcmus.edu.vn"},
    ]
    assert body["total"] == 2


def test_eligible_students_are_searchable_and_paged(
    client: TestClient, clock: FixedClock, admin: int, engine: Engine
) -> None:
    eligible(engine, *[f"2100{n:04d}" for n in range(12)], "30000001")

    first = get(client, clock, admin, STUDENTS, page=1).json()
    second = get(client, clock, admin, STUDENTS, page=2).json()
    found = get(client, clock, admin, STUDENTS, q=" 3000 ").json()

    assert (len(first["items"]), len(second["items"]), first["total"]) == (10, 3, 13)
    assert [i["mssv"] for i in found["items"]] == ["30000001"]


# --- organizer requests (F9) -------------------------------------------------------------------


def test_requests_list_pending_and_decided_with_applicant_and_admin(
    client: TestClient,
    clock: FixedClock,
    admin: int,
    make: Callable[..., int],
    engine: Engine,
) -> None:
    pending_user = make("p@x.test", full_name="Pending One")
    decided_user = make("d@x.test", full_name="Decided One")
    with engine.begin() as db:
        db.execute(
            insert(OrganizerRequest).values(
                applicant_id=decided_user,
                request_note="Club",
                status="Approved",
                submitted_at=T0,
                decided_by=admin,
                decision_note="Ok",
                decided_at=T0 + timedelta(minutes=5),
            )
        )
        db.execute(
            insert(OrganizerRequest).values(
                applicant_id=pending_user, status="Pending", submitted_at=T0 + timedelta(hours=1)
            )
        )

    items = get(client, clock, admin, REQUESTS).json()["items"]

    assert [i["status"] for i in items] == ["Approved", "Pending"]
    assert items[0]["applicant"]["email"] == "d@x.test"
    assert items[0]["decidedBy"] == {"id": admin, "fullName": "Root Admin"}
    assert items[0]["decisionNote"] == "Ok"
    assert items[0]["submittedAt"].endswith("+07:00")
    assert items[1]["decidedBy"] is None
    assert "passwordHash" not in str(items)


def test_requests_filter_by_status_and_keep_a_stable_order(
    client: TestClient, clock: FixedClock, admin: int, make: Callable[..., int], engine: Engine
) -> None:
    applicants = [make(f"a{n}@x.test") for n in range(12)]
    with engine.begin() as db:
        for applicant in applicants:  # same submission time: the id breaks the tie
            db.execute(
                insert(OrganizerRequest).values(
                    applicant_id=applicant, status="Pending", submitted_at=T0
                )
            )

    first = get(client, clock, admin, REQUESTS, status="Pending", page=1).json()
    second = get(client, clock, admin, REQUESTS, status="Pending", page=2).json()
    none = get(client, clock, admin, REQUESTS, status="Approved").json()

    ids = [i["id"] for i in first["items"] + second["items"]]
    assert ids == sorted(ids) and len(set(ids)) == 12
    assert (first["total"], none["total"], none["items"]) == (12, 0, [])
    assert get(client, clock, admin, REQUESTS, status="Maybe").status_code == 422


def test_listing_changes_nothing(
    client: TestClient, clock: FixedClock, admin: int, make: Callable[..., int], engine: Engine
) -> None:
    make("u@x.test")
    with engine.connect() as db:
        before = db.scalar(select(func.count()).select_from(IdentityAction))

    for path in (ACCOUNTS, STUDENTS, REQUESTS):
        get(client, clock, admin, path)

    with engine.connect() as db:
        assert db.scalar(select(func.count()).select_from(IdentityAction)) == before
