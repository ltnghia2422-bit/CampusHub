"""F09-A student to-do items (PA2 FR-57, optional extension; change request #180)."""

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier
from typing import Any

import pytest
from fastapi.testclient import TestClient
from identity_support import T0, account, change, revoke, tokens_for
from sqlalchemy import Engine, insert, select, update
from sqlalchemy.exc import IntegrityError
from support import event_row

from app.core.clock import FixedClock, get_clock
from app.core.database import build_session_factory, get_store
from app.core.store import SQLAlchemyStore
from app.core.tokens import get_token_service
from app.main import create_app
from app.models import AccountStatus, Event, EventStatus, StudentTodo

ROOT = "/api/students/me/todos"
BODY = {"academicYear": "2026-2027", "semester": "1", "title": "Read chapter 3"}


class _NoReleaseTask:
    def tick(self) -> int:
        return 0


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(T0)


@pytest.fixture
def client(engine: Engine, clock: FixedClock):
    store = SQLAlchemyStore(build_session_factory(engine))
    app = create_app(release_task=_NoReleaseTask())  # type: ignore[arg-type]
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_token_service] = lambda: tokens_for(clock)
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sign_in(clock: FixedClock):
    def headers(user_id: int) -> dict[str, str]:
        return {"Authorization": "Bearer " + tokens_for(clock).issue(user_id).token}

    return headers


def _event(engine: Engine, status: EventStatus) -> int:
    owner = account(engine, organizer_enabled=True)
    with engine.begin() as db:
        values = event_row(owner, status=status)
        if status == EventStatus.CANCELLED:
            values |= {"cancelled_at": T0, "cancellation_reason": "Room unavailable"}
        return int(db.scalar(insert(Event).values(**values).returning(Event.id)))


def _create(client: TestClient, headers: dict[str, str], **extra: Any):
    return client.post(ROOT, headers=headers, json={**BODY, **extra})


def test_FR_57_crud_round_trip_uses_server_clock(engine, client, sign_in, clock):
    headers = sign_in(account(engine, student=True))
    due = "2026-12-25T09:00:00+00:00"
    created = _create(client, headers, description="Pages 40-60", dueDate=due)
    assert created.status_code == 201
    item = created.json()
    assert item["isCompleted"] is False and item["relatedEventId"] is None
    assert item["createdAt"] == item["updatedAt"] == "2030-01-10T09:00:00+07:00"
    assert item["dueDate"] == "2026-12-25T16:00:00+07:00"

    clock.advance(timedelta(minutes=30))
    done = client.patch(f"{ROOT}/{item['id']}", headers=headers, json={"isCompleted": True})
    assert done.status_code == 200
    assert done.json()["isCompleted"] is True
    assert done.json()["title"] == "Read chapter 3"
    assert done.json()["createdAt"] == item["createdAt"]
    assert done.json()["updatedAt"] == "2030-01-10T09:30:00+07:00"

    cleared = client.patch(
        f"{ROOT}/{item['id']}", headers=headers, json={"description": None, "dueDate": None}
    )
    assert cleared.json()["description"] is None and cleared.json()["dueDate"] is None
    assert client.delete(f"{ROOT}/{item['id']}", headers=headers).status_code == 204
    assert client.get(ROOT, headers=headers).json() == {"items": []}
    assert client.delete(f"{ROOT}/{item['id']}", headers=headers).status_code == 404


def test_FR_57_list_filters_by_year_and_semester(engine, client, sign_in):
    headers = sign_in(account(engine, student=True))
    for year, term, title in [
        ("2026-2027", "1", "a"),
        ("2026-2027", "2", "b"),
        ("2025-2026", "1", "c"),
        ("2026-2027", "1", "d"),
    ]:
        assert (
            _create(client, headers, academicYear=year, semester=term, title=title).status_code
            == 201
        )

    def titles(query: str) -> list[str]:
        response = client.get(f"{ROOT}{query}", headers=headers)
        assert response.status_code == 200
        return [item["title"] for item in response.json()["items"]]

    assert titles("") == ["a", "d", "b", "c"]
    assert titles("?academicYear=2026-2027") == ["a", "d", "b"]
    assert titles("?academicYear=2026-2027&semester=1") == ["a", "d"]
    # The group specification names the parameter `academic_year`; both spellings work.
    assert titles("?academic_year=2026-2027&semester=1") == ["a", "d"]
    assert titles("?academic_year=2025-2026") == ["c"]
    assert titles("?academicYear=2026-2027&academic_year=2025-2026") == ["a", "d", "b"]
    assert titles("?semester=1") == ["a", "d", "c"]
    assert titles("?academicYear=2030-2031") == []
    for bad in ("?academicYear=2026-2028", "?academic_year=2026-2028", "?semester=9"):
        assert client.get(f"{ROOT}{bad}", headers=headers).status_code == 422


def test_NFR_10_students_cannot_see_or_change_each_others_items(engine, client, sign_in):
    owner, other = sign_in(account(engine, student=True)), sign_in(account(engine, student=True))
    mine = _create(client, owner).json()["id"]
    assert client.get(ROOT, headers=other).json() == {"items": []}
    for call in (
        client.patch(f"{ROOT}/{mine}", headers=other, json={"title": "stolen"}),
        client.delete(f"{ROOT}/{mine}", headers=other),
    ):
        assert call.status_code == 404
        assert call.json()["error"]["code"] == "not_found"
    kept = client.get(ROOT, headers=owner).json()["items"]
    assert [(item["id"], item["title"]) for item in kept] == [(mine, "Read chapter 3")]


def test_authorization_is_checked_on_every_request(engine, client, sign_in, clock):
    student = account(engine, student=True)
    headers = sign_in(student)
    assert client.get(ROOT).status_code == 401
    assert client.get(ROOT, headers={"Authorization": "Bearer nonsense"}).status_code == 401
    assert client.get(ROOT, headers=sign_in(account(engine))).status_code == 403
    assert _create(client, sign_in(account(engine))).status_code == 403
    assert _create(client, headers).status_code == 201

    change(engine, student, mssv=None)  # The MSSV is revoked between two requests.
    assert client.get(ROOT, headers=headers).status_code == 403
    assert _create(client, headers).status_code == 403
    restored = account(engine, student=True, status=AccountStatus.DISABLED)
    assert client.get(ROOT, headers=sign_in(restored)).status_code == 403

    issued = tokens_for(clock).issue(account(engine, student=True))
    revoke(engine, issued)
    assert client.get(ROOT, headers={"Authorization": "Bearer " + issued.token}).status_code == 401


def test_FR_57_1_link_only_to_published_events(engine, client, sign_in):
    headers = sign_in(account(engine, student=True))
    published = _event(engine, EventStatus.PUBLISHED)
    item = _create(client, headers, relatedEventId=published).json()
    assert item["relatedEventId"] == published
    for status in (EventStatus.DRAFT, EventStatus.CANCELLED, EventStatus.PENDING_APPROVAL):
        refused = _create(client, headers, relatedEventId=_event(engine, status))
        assert refused.status_code == 422
        assert refused.json()["error"]["code"] == "validation_error"
    assert _create(client, headers, relatedEventId=2**62).status_code == 422

    draft = _event(engine, EventStatus.DRAFT)
    url = f"{ROOT}/{item['id']}"
    assert client.patch(url, headers=headers, json={"relatedEventId": draft}).status_code == 422
    assert client.get(ROOT, headers=headers).json()["items"][0]["relatedEventId"] == published

    # An event cancelled later does not block other edits of the item.
    with engine.begin() as db:
        db.execute(
            update(Event)
            .where(Event.id == published)
            .values(status="Cancelled", cancelled_at=T0, cancellation_reason="Room unavailable")
        )
    edited = client.patch(
        url, headers=headers, json={"title": "Still mine", "relatedEventId": published}
    )
    assert edited.status_code == 200 and edited.json()["relatedEventId"] == published
    unlinked = client.patch(url, headers=headers, json={"relatedEventId": None})
    assert unlinked.json()["relatedEventId"] is None


@pytest.mark.parametrize(
    "payload",
    [
        {"academicYear": "2026-2028"},
        {"academicYear": "2026/2027"},
        {"academicYear": "26-27"},
        {"academicYear": "٢٠٢٦-٢٠٢٧"},
        {"semester": "4"},
        {"semester": 1},
        {"title": ""},
        {"title": "   "},
        {"title": "x" * 201},
        {"description": "x" * 2001},
        {"dueDate": "2026-12-25T09:00:00"},
        {"relatedEventId": 0},
        {"relatedEventId": "1"},
        {"userId": 7},
        {"isCompleted": True},
    ],
)
def test_create_rejects_invalid_input(engine, client, sign_in, payload):
    headers = sign_in(account(engine, student=True))
    response = _create(client, headers, **payload)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert client.get(ROOT, headers=headers).json() == {"items": []}


@pytest.mark.parametrize(
    "payload",
    [{}, {"title": None}, {"isCompleted": None}, {"semester": None}, {"isCompleted": "yes"}],
)
def test_update_rejects_invalid_input(engine, client, sign_in, payload):
    headers = sign_in(account(engine, student=True))
    item = _create(client, headers).json()
    assert client.patch(f"{ROOT}/{item['id']}", headers=headers, json=payload).status_code == 422
    assert client.get(ROOT, headers=headers).json()["items"][0]["title"] == "Read chapter 3"


def test_title_is_trimmed_and_path_id_is_validated(engine, client, sign_in):
    headers = sign_in(account(engine, student=True))
    assert _create(client, headers, title="  padded  ").json()["title"] == "padded"
    assert client.patch(f"{ROOT}/0", headers=headers, json={"title": "x"}).status_code == 422
    assert client.delete(f"{ROOT}/abc", headers=headers).status_code == 422
    assert client.delete(f"{ROOT}/{2**63 - 1}", headers=headers).status_code == 404


def test_concurrent_edits_of_one_item_both_apply(engine, client, sign_in):
    headers = sign_in(account(engine, student=True))
    url = f"{ROOT}/{_create(client, headers).json()['id']}"
    barrier = Barrier(2, timeout=20)

    def patch(payload: dict[str, Any]) -> int:
        barrier.wait()
        return client.patch(url, headers=headers, json=payload).status_code

    with ThreadPoolExecutor(2) as pool:
        first = pool.submit(patch, {"title": "Renamed"})
        second = pool.submit(patch, {"isCompleted": True})
        assert (first.result(30), second.result(30)) == (200, 200)
    row = client.get(ROOT, headers=headers).json()["items"][0]
    assert (row["title"], row["isCompleted"]) == ("Renamed", True)


def test_database_constraints_back_the_api_rules(engine):
    user = account(engine, student=True)
    base = {
        "user_id": user,
        "academic_year": "2026-2027",
        "semester": "1",
        "title": "ok",
        "created_at": datetime(2030, 1, 1, tzinfo=UTC),
    }
    for bad in (
        {"title": " "},
        {"title": " lead"},
        {"academic_year": "2026-27"},
        {"semester": "0"},
        {"description": "x" * 2001},
        {"related_event_id": 2**62},
    ):
        with pytest.raises(IntegrityError), engine.begin() as db:
            db.execute(insert(StudentTodo).values(**{**base, **bad}))
    with engine.begin() as db:
        db.execute(insert(StudentTodo).values(**base))
        saved = db.scalar(select(StudentTodo.is_completed).where(StudentTodo.user_id == user))
    assert saved is False
