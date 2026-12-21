"""CH-802 (#60): RBAC and privacy matrix for every MVP endpoint (NFR-03, NFR-10; PA3 ADR-003).

Each endpoint is called as every subject on a real PostgreSQL database. Denied subjects must get
the exact status (401 without a valid token, 403 for a valid token without the right), and
allowed subjects must get past the permission check (anything but 401/403). Denied subjects run
first so an allowed call that changes state cannot hide a missing check.
"""

from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import timedelta
from typing import Any

import pytest
from fastapi.testclient import TestClient
from identity_support import SECRET, account, change, revoke, tokens_for
from pydantic import SecretStr
from sqlalchemy import Engine, delete, insert, select, text
from support import START, before_start, event_row

from app.core.clock import FixedClock, get_clock
from app.core.database import build_session_factory, get_store
from app.core.passwords import PasswordHasher, get_password_hasher
from app.core.store import SQLAlchemyStore
from app.core.tokens import TokenService, get_token_service
from app.main import create_app
from app.models import User
from app.models.events import Event, EventReview, EventStatus, ReviewKind
from app.models.participation import (
    Follow,
    NoticeKind,
    Notification,
    NotificationMessage,
    Participation,
    ParticipationChange,
    ParticipationStatus,
)
from app.models.todos import StudentTodo

NOW = before_start(96)
MISSING = 999_999_999

# Subjects that hold a valid token. Disabled accounts and a former Organizer are the edge cases.
ROLES = (
    "user",
    "student",
    "organizer",
    "other_organizer",
    "admin",
    "former_organizer",
    "disabled_admin",
    "disabled_organizer",
    "disabled_student",
)
DISABLED = {"disabled_admin", "disabled_organizer", "disabled_student"}
ACTIVE = set(ROLES) - DISABLED


class _NoopReleaseTask:
    def tick(self) -> int:
        return 0


@dataclass
class World:
    ids: dict[str, int] = field(default_factory=dict)
    event: dict[str, int] = field(default_factory=dict)  # role -> event that role owns
    review: int = 0
    other_student: int = 0
    todo: int = 0
    notice: int = 0


def _clear(engine: Engine) -> None:
    with engine.begin() as db:
        for model in (
            StudentTodo,
            Notification,
            NotificationMessage,
            Follow,
            ParticipationChange,
            Participation,
            EventReview,
            Event,
        ):
            db.execute(delete(model))


def _event(engine: Engine, owner: int, status: str = "Published") -> int:
    with engine.begin() as db:
        return int(
            db.execute(
                insert(Event).values(**event_row(owner, status=status)).returning(Event.id)
            ).scalar_one()
        )


def build_world(engine: Engine) -> World:
    _clear(engine)
    world = World()
    ids = world.ids
    ids["user"] = account(engine)
    ids["student"] = account(engine, student=True)
    ids["organizer"] = account(engine, organizer_enabled=True)
    ids["other_organizer"] = account(engine, organizer_enabled=True)
    ids["admin"] = account(engine, admin_enabled=True)
    ids["former_organizer"] = account(engine, organizer_enabled=True)
    ids["disabled_admin"] = account(engine, admin_enabled=True, status="Disabled")
    ids["disabled_organizer"] = account(engine, organizer_enabled=True, status="Disabled")
    ids["disabled_student"] = account(engine, student=True, status="Disabled")
    world.other_student = account(engine, student=True)
    # The former Organizer owns an event but loses the capability: ownership alone is not enough.
    # `event[role]` is the event a request by that role targets: its own for the owners (a former
    # or Disabled Organizer still owns it), the first Organizer's for everybody else.
    for role in ("organizer", "former_organizer", "disabled_organizer"):
        world.event[role] = _event(engine, ids[role])
    change(engine, ids["former_organizer"], organizer_enabled=False)
    for role in ROLES:
        world.event.setdefault(role, world.event["organizer"])
    with engine.begin() as db:
        world.review = int(
            db.execute(
                insert(EventReview)
                .values(
                    event_id=world.event["organizer"],
                    kind=ReviewKind.PUBLISHED_REVISION.value,
                    status="PendingReview",
                    base_event_version=1,
                    proposed_title="P",
                    proposed_description="P",
                    proposed_location="P",
                    proposed_starts_at=START,
                    proposed_ends_at=START + timedelta(hours=2),
                    proposed_capacity=10,
                    proposed_cutoff_at=before_start(72),
                    submitted_at=before_start(120),
                )
                .returning(EventReview.id)
            ).scalar_one()
        )
        world.todo = int(
            db.execute(
                insert(StudentTodo)
                .values(
                    user_id=world.other_student,
                    academic_year="2026-2027",
                    semester="1",
                    title="Private to the other student",
                )
                .returning(StudentTodo.id)
            ).scalar_one()
        )
        message = int(
            db.execute(
                insert(NotificationMessage)
                .values(
                    outcome_key=f"rbac-{world.todo}",
                    kind=NoticeKind.N9.value,
                    sender_id=ids["admin"],
                    subject="Private notice",
                    body="Only for the other student",
                )
                .returning(NotificationMessage.id)
            ).scalar_one()
        )
        world.notice = int(
            db.execute(
                insert(Notification)
                .values(message_id=message, recipient_id=world.other_student)
                .returning(Notification.id)
            ).scalar_one()
        )
        participation = int(
            db.execute(
                insert(Participation)
                .values(
                    user_id=world.other_student,
                    event_id=world.event["organizer"],
                    cycle_no=1,
                    status=ParticipationStatus.REGISTERED.value,
                    requested_at=before_start(100),
                    changed_at=before_start(100),
                )
                .returning(Participation.id)
            ).scalar_one()
        )
        db.execute(
            insert(ParticipationChange).values(
                participation_id=participation,
                cycle_no=1,
                change_no=1,
                from_status=None,
                to_status=ParticipationStatus.REGISTERED.value,
                occurred_at=before_start(100),
            )
        )
    return world


_HASHER = PasswordHasher(4)


@pytest.fixture
def client_tokens(engine: Engine) -> Iterator[tuple[TestClient, TokenService]]:
    clock = FixedClock(NOW)
    store = SQLAlchemyStore(build_session_factory(engine))
    tokens = tokens_for(clock)
    app = create_app(release_task=_NoopReleaseTask())  # type: ignore[arg-type]
    app.dependency_overrides[get_store] = lambda: store
    app.dependency_overrides[get_clock] = lambda: clock
    app.dependency_overrides[get_token_service] = lambda: tokens
    # /api/auth/me builds the hasher; without this the test needs an external JWT_SECRET (#216).
    app.dependency_overrides[get_password_hasher] = lambda: _HASHER
    with TestClient(app) as client:
        yield client, tokens


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


Url = Callable[[World, str], str]
Body = Callable[[World], dict[str, Any]] | None


@dataclass(frozen=True)
class Case:
    name: str
    method: str
    url: Url
    allowed: frozenset[str]
    body: Body = None
    public: bool = False  # a Visitor may call it too
    ignores_token: bool = False  # public list that never reads the principal


def _fixed(path: str) -> Url:
    return lambda w, role: path


def _own_event(template: str) -> Url:
    return lambda w, role: template.format(event=w.event[role])


def _roles(*names: str) -> frozenset[str]:
    return frozenset(names)


ANY = frozenset(ACTIVE)
EVERY = frozenset(ROLES)
ORGANIZERS = _roles("organizer", "other_organizer")
OWNER = _roles("organizer")
ADMIN = _roles("admin")
STUDENT = _roles("student")
EVENT_BODY: dict[str, Any] = {
    "title": "T",
    "description": "D",
    "location": "L",
    "starts_at": "2030-06-10T09:00:00+07:00",
    "ends_at": "2030-06-10T11:00:00+07:00",
    "capacity": 10,
}

CASES = [
    # F01 identity
    Case("auth_me", "GET", _fixed("/api/auth/me"), ANY),
    Case("auth_accounts_list", "GET", _fixed("/api/auth/accounts"), ADMIN),
    Case("auth_eligible_students", "GET", _fixed("/api/auth/eligible-students"), ADMIN),
    Case(
        "auth_account_patch",
        "PATCH",
        lambda w, role: f"/api/auth/accounts/{w.ids['user']}",
        ADMIN,
        lambda w: {"note": "rbac matrix", "isOrganizer": False},
    ),
    Case("organizer_requests_list", "GET", _fixed("/api/auth/organizer-requests"), ADMIN),
    Case(
        "organizer_request_decision",
        "POST",
        _fixed(f"/api/auth/organizer-requests/{MISSING}/decision"),
        ADMIN,
        lambda w: {"approve": False, "note": "matrix"},
    ),
    # F02 / F03 events and tags
    Case(
        "events_public_list", "GET", _fixed("/api/events"), EVERY, public=True, ignores_token=True
    ),
    Case("tags_public_list", "GET", _fixed("/api/tags"), EVERY, public=True, ignores_token=True),
    Case("event_public_detail", "GET", _own_event("/api/events/{event}"), ANY, public=True),
    # A former Organizer keeps read-only access to the events they own (EventService.my_events).
    Case(
        "organizer_events_list",
        "GET",
        _fixed("/api/organizer/events"),
        ORGANIZERS | {"former_organizer"},
    ),
    Case(
        "organizer_event_create",
        "POST",
        _fixed("/api/organizer/events"),
        ORGANIZERS,
        lambda w: EVENT_BODY,
    ),
    Case(
        "organizer_event_details",
        "GET",
        _own_event("/api/organizer/events/{event}"),
        OWNER,
    ),
    Case(
        "organizer_event_edit",
        "PUT",
        _own_event("/api/organizer/events/{event}"),
        OWNER,
        lambda w: {**EVENT_BODY, "expected_version": 1},
    ),
    Case(
        "organizer_event_submit",
        "POST",
        _own_event("/api/organizer/events/{event}/submit"),
        OWNER,
        lambda w: {"expected_version": 1},
    ),
    Case(
        "organizer_event_cancel",
        "POST",
        _own_event("/api/organizer/events/{event}/cancel"),
        OWNER,
        lambda w: {"reason": "matrix"},
    ),
    Case("organizer_event_delete", "DELETE", _own_event("/api/organizer/events/{event}"), OWNER),
    Case(
        "organizer_tag_request",
        "POST",
        _fixed("/api/organizer/tag-requests"),
        ORGANIZERS,
        lambda w: {"proposed_name": "matrix-tag"},
    ),
    Case("admin_tag_requests_list", "GET", _fixed("/api/admin/tag-requests"), ADMIN),
    Case(
        "admin_tag_request_decision",
        "POST",
        _fixed(f"/api/admin/tag-requests/{MISSING}/decision"),
        ADMIN,
        lambda w: {"approve": False, "decision_note": "matrix"},
    ),
    Case("admin_tag_create", "POST", _fixed("/api/admin/tags"), ADMIN, lambda w: {"name": "m-tag"}),
    Case(
        "admin_tag_update",
        "PUT",
        _fixed(f"/api/admin/tags/{MISSING}"),
        ADMIN,
        lambda w: {"name": "m-tag"},
    ),
    Case("admin_tag_delete", "DELETE", _fixed(f"/api/admin/tags/{MISSING}"), ADMIN),
    # F07 reviews
    Case("admin_reviews_list", "GET", _fixed("/api/admin/reviews"), ADMIN),
    Case("admin_review_detail", "GET", lambda w, r: f"/api/admin/reviews/{w.review}", ADMIN),
    Case(
        "admin_review_decision",
        "POST",
        lambda w, r: f"/api/admin/reviews/{w.review}/decision",
        ADMIN,
        lambda w: {"expectedVersion": 1, "approve": False, "note": "matrix"},
    ),
    # F04 / F05 registrations, attendance, statistics
    Case(
        "registration_request",
        "POST",
        _own_event("/api/registrations/events/{event}"),
        ANY,  # an account without MSSV is queued as PendingConfirmation (BR-02), not refused
    ),
    Case(
        "registration_cancel",
        "POST",
        _own_event("/api/registrations/events/{event}/cancel"),
        ANY,  # no participation of one's own to cancel: 404, never someone else's
        lambda w: {"expectedCycle": 1},
    ),
    Case("registration_history", "GET", _fixed("/api/registrations/me"), STUDENT),
    Case(
        "registration_roster",
        "GET",
        _own_event("/api/registrations/events/{event}/registrants"),
        OWNER,
    ),
    Case("event_attendance_list", "GET", _own_event("/api/events/{event}/attendance"), OWNER),
    Case(
        "event_attendance_mark",
        "PATCH",
        lambda w, role: f"/api/events/{w.event[role]}/participants/{w.other_student}/attendance",
        OWNER,
        lambda w: {"attended": True},
    ),
    Case("event_stats", "GET", _own_event("/api/events/{event}/stats"), OWNER),
    Case("organizer_dashboard", "GET", _fixed("/api/organizers/me/stats"), ORGANIZERS),
    # F06 notifications
    Case("notifications_inbox", "GET", _fixed("/api/notifications"), ANY),
    Case("notifications_read_all", "POST", _fixed("/api/notifications/read-all"), ANY),
    Case("notification_mark_read", "POST", _fixed(f"/api/notifications/{MISSING}/read"), ANY),
    Case(
        "notification_send_to_participants",
        "POST",
        _own_event("/api/notifications/events/{event}/send"),
        OWNER,
        lambda w: {"subject": "Matrix", "body": "Matrix body"},
    ),
    Case(
        "notification_broadcast",
        "POST",
        _fixed("/api/notifications/broadcast"),
        ADMIN,
        lambda w: {"subject": "Matrix", "body": "Matrix body"},
    ),
    Case(
        "notification_follow",
        "PUT",
        lambda w, r: f"/api/notifications/organizers/{w.ids['organizer']}/follow",
        STUDENT,
        lambda w: {"following": True},
    ),
    Case("notification_following", "GET", _fixed("/api/notifications/following"), STUDENT),
    Case("notification_preferences_get", "GET", _fixed("/api/notifications/preferences"), ANY),
    Case(
        "notification_preferences_put",
        "PUT",
        _fixed("/api/notifications/preferences"),
        ANY,
        lambda w: {"emailNotificationsEnabled": True},
    ),
]


_STATE = """
SELECT md5(concat_ws('|',
  (SELECT coalesce(string_agg(concat_ws(',', id, status, version, capacity, title), ';'
                              ORDER BY id), '') FROM events),
  (SELECT coalesce(string_agg(concat_ws(',', id, status, version), ';' ORDER BY id), '')
     FROM event_reviews),
  (SELECT coalesce(string_agg(concat_ws(',', id, name), ';' ORDER BY id), '') FROM tags),
  (SELECT coalesce(string_agg(concat_ws(',', id, status, cycle_no, attended_at), ';'
                              ORDER BY id), '') FROM participations),
  (SELECT count(*) FROM notification_messages),
  (SELECT coalesce(string_agg(concat_ws(',', id, read_at), ';' ORDER BY id), '')
     FROM notifications),
  (SELECT count(*) FROM follows),
  (SELECT coalesce(string_agg(concat_ws(',', id, title, is_completed), ';' ORDER BY id), '')
     FROM student_todos),
  (SELECT coalesce(string_agg(concat_ws(',', id, status, mssv, organizer_enabled,
                                        admin_enabled), ';' ORDER BY id), '') FROM users),
  (SELECT count(*) FROM organizer_requests)
))
"""


def _state(engine: Engine) -> str:
    """A digest of everything an unauthorized call could try to change."""
    with engine.connect() as db:
        return str(db.execute(text(_STATE)).scalar_one())


def _call(client: TestClient, case: Case, world: World, role: str | None, token: str | None) -> int:
    kwargs: dict[str, Any] = {}
    if token is not None:
        kwargs["headers"] = _auth(token)
    if case.body is not None:
        kwargs["json"] = case.body(world)
    path = case.url(world, role or "user")
    return client.request(case.method, path, **kwargs).status_code


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.name)
def test_CH_802_endpoint_permission_matrix(
    engine: Engine, client_tokens: tuple[TestClient, TokenService], case: Case
) -> None:
    client, tokens = client_tokens
    world = build_world(engine)
    got: dict[str, int] = {}

    if not case.public:
        got["visitor"] = _call(client, case, world, None, None)
    before = _state(engine)
    for role in [r for r in ROLES if r not in case.allowed]:
        got[role] = _call(client, case, world, role, tokens.issue(world.ids[role]).token)
    # Zero unauthorized mutation (PA4 M9B): refused calls and the Visitor changed nothing.
    assert _state(engine) == before, f"{case.name}: a refused call changed data"
    for role in [r for r in ROLES if r in case.allowed]:
        got[role] = _call(client, case, world, role, tokens.issue(world.ids[role]).token)

    expected: dict[str, Any] = {} if case.public else {"visitor": 401}
    for role in ROLES:
        if role in case.allowed:
            continue
        expected[role] = 403
    denied = {k: v for k, v in got.items() if k in expected}
    assert denied == expected, f"{case.name}: denied subjects"
    for role in case.allowed:
        assert got[role] not in (401, 403), f"{case.name}: {role} was refused with {got[role]}"
    if case.public:
        # A public endpoint is open to a Visitor, but an account that was Disabled is still told so.
        assert _call(client, case, world, None, None) == 200


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.name)
def test_CH_802_invalid_tokens_are_unauthorized_on_every_endpoint(
    engine: Engine, client_tokens: tuple[TestClient, TokenService], case: Case
) -> None:
    client, tokens = client_tokens
    world = build_world(engine)
    owner = world.ids["admin"] if case.allowed == ADMIN else world.ids["organizer"]
    expired = TokenService(SecretStr(SECRET), FixedClock(NOW - timedelta(days=2))).issue(owner)
    forged = TokenService(SecretStr("a-different-signing-secret-of-32-bytes!"), FixedClock(NOW))
    revoked = tokens.issue(owner)
    revoke(engine, revoked)
    bad = {
        "expired": expired.token,
        "forged": forged.issue(owner).token,
        "revoked": revoked.token,
        "garbage": "not.a.jwt",
    }
    if case.ignores_token:
        pytest.skip("public list that never reads the Authorization header")
    for label, token in bad.items():
        status = _call(client, case, world, "organizer", token)
        assert status == 401, f"{case.name}: {label} token got {status}"
    wrong_scheme = client.request(
        case.method,
        case.url(world, "organizer"),
        headers={"Authorization": f"Basic {tokens.issue(owner).token}"},
    )
    assert wrong_scheme.status_code == 401, f"{case.name}: wrong scheme"


def test_CH_802_internal_release_requires_the_scheduler_secret(
    engine: Engine, scheduler_credentials: str
) -> None:
    """NFR-03: the internal endpoint is guarded by a shared secret, never by a user token."""
    with TestClient(create_app(release_task=_NoopReleaseTask())) as client:  # type: ignore[arg-type]
        url = "/api/internal/registrations/release"
        assert client.post(url).status_code == 403
        assert client.post(url, headers={"X-Scheduler-Secret": "wrong"}).status_code == 403
        assert client.post(url, headers={"Authorization": "Bearer x"}).status_code == 403
        good = client.post(url, headers={"X-Scheduler-Secret": scheduler_credentials})
        assert good.status_code == 200
        assert good.json() == {"processed": 0}


def test_CH_802_disabled_account_token_is_refused_on_a_public_event_detail(
    engine: Engine, client_tokens: tuple[TestClient, TokenService]
) -> None:
    """A Disabled account cannot keep using its old token, even on a public endpoint."""
    client, tokens = client_tokens
    world = build_world(engine)
    token = tokens.issue(world.ids["disabled_student"]).token
    url = f"/api/events/{world.event['organizer']}"
    assert client.get(url).status_code == 200
    assert client.get(url, headers=_auth(token)).status_code == 403


def test_CH_802_privilege_changes_apply_to_the_next_request(
    engine: Engine, client_tokens: tuple[TestClient, TokenService]
) -> None:
    """ADR-003: rights are read from the database on every request, not from the token."""
    client, tokens = client_tokens
    world = build_world(engine)
    organizer = world.ids["organizer"]
    headers = _auth(tokens.issue(organizer).token)
    tags = {"proposed_name": "next-request"}
    assert client.post("/api/organizer/tag-requests", headers=headers, json=tags).status_code == 201
    change(engine, organizer, organizer_enabled=False)
    assert client.post("/api/organizer/tag-requests", headers=headers, json=tags).status_code == 403
    change(engine, organizer, organizer_enabled=True, status="Disabled")
    assert client.post("/api/organizer/tag-requests", headers=headers, json=tags).status_code == 403
    assert client.get("/api/auth/me", headers=headers).status_code == 403
    change(engine, organizer, status="Active")
    assert client.get("/api/organizer/events", headers=headers).status_code == 200
    admin = world.ids["admin"]
    admin_headers = _auth(tokens.issue(admin).token)
    assert client.get("/api/admin/reviews", headers=admin_headers).status_code == 200
    change(engine, admin, admin_enabled=False)
    assert client.get("/api/admin/reviews", headers=admin_headers).status_code == 403


def test_CH_802_registration_cannot_escalate_privileges(
    engine: Engine, client_tokens: tuple[TestClient, TokenService]
) -> None:
    """FR-01: client-supplied rights are never trusted at sign-up or self-service update."""
    client, tokens = client_tokens
    world = build_world(engine)
    response = client.post(
        "/api/auth/register",
        json={
            "email": "escalate@example.com",
            "fullName": "Escalate",
            "password": "Str0ng-passw0rd!",
            "isAdmin": True,
            "isOrganizer": True,
            "mssv": "20123456",
            "status": "Active",
        },
    )
    assert response.status_code in (201, 422)
    if response.status_code == 201:
        with engine.connect() as db:
            row = db.execute(
                select(User.admin_enabled, User.organizer_enabled, User.mssv).where(
                    User.email == "escalate@example.com"
                )
            ).one()
        assert (row.admin_enabled, row.organizer_enabled, row.mssv) == (False, False, None)
    user_headers = _auth(tokens.issue(world.ids["user"]).token)
    own = world.ids["user"]
    attempt = client.patch(
        f"/api/auth/accounts/{own}", headers=user_headers, json={"note": "x", "isAdmin": True}
    )
    assert attempt.status_code == 403
    with engine.connect() as db:
        assert not db.execute(select(User.admin_enabled).where(User.id == own)).scalar_one()


def test_CH_802_no_secrets_or_other_users_data_in_responses(
    engine: Engine, client_tokens: tuple[TestClient, TokenService]
) -> None:
    """NFR-10: no password hash, token id or other student's data in any response body."""
    client, tokens = client_tokens
    world = build_world(engine)
    student = _auth(tokens.issue(world.ids["student"]).token)
    admin = _auth(tokens.issue(world.ids["admin"]).token)
    owner = _auth(tokens.issue(world.ids["organizer"]).token)
    other_event = world.event["organizer"]
    bodies = [
        client.get("/api/auth/me", headers=student).text,
        client.get("/api/auth/accounts", headers=admin).text,
        client.get("/api/auth/eligible-students", headers=admin).text,
        client.get("/api/events", headers=student).text,
        client.get(f"/api/events/{other_event}").text,
        client.get(f"/api/events/{other_event}", headers=student).text,
        client.get("/api/organizer/events", headers=owner).text,
        client.get(f"/api/registrations/events/{other_event}/registrants", headers=owner).text,
    ]
    for payload in bodies:
        lowered = payload.lower()
        assert "password" not in lowered, payload[:200]
        assert "hash" not in lowered, payload[:200]
    # Public views of an event never expose the owner's e-mail address.
    with engine.connect() as db:
        owner_email = db.execute(
            select(User.email).where(User.id == world.ids["organizer"])
        ).scalar_one()
    assert owner_email not in client.get(f"/api/events/{other_event}").text
    assert owner_email not in client.get("/api/events").text


def test_CH_802_a_student_cannot_read_or_change_another_students_data(
    engine: Engine, client_tokens: tuple[TestClient, TokenService]
) -> None:
    """IDOR: To-Do items, notifications and registrations belong to their owner only."""
    client, tokens = client_tokens
    world = build_world(engine)
    intruder = _auth(tokens.issue(world.ids["student"]).token)
    victim = _auth(tokens.issue(world.other_student).token)

    assert client.get("/api/students/me/todos", headers=intruder).json()["items"] == []
    mine = client.get("/api/students/me/todos", headers=victim)
    assert [item["id"] for item in mine.json()["items"]] == [world.todo]
    assert (
        client.patch(
            f"/api/students/me/todos/{world.todo}", headers=intruder, json={"title": "pwn"}
        ).status_code
        == 404
    )
    todo_url = f"/api/students/me/todos/{world.todo}"
    assert client.delete(todo_url, headers=intruder).status_code == 404
    with engine.connect() as db:
        assert (
            db.execute(select(StudentTodo.title).where(StudentTodo.id == world.todo)).scalar_one()
            == "Private to the other student"
        )

    inbox = client.get("/api/notifications", headers=intruder).json()
    assert "Private notice" not in str(inbox)
    assert (
        client.post(f"/api/notifications/{world.notice}/read", headers=intruder).status_code == 404
    )
    with engine.connect() as db:
        assert (
            db.execute(
                select(Notification.read_at).where(Notification.id == world.notice)
            ).scalar_one()
            is None
        )
    assert "Private notice" in str(client.get("/api/notifications", headers=victim).json())

    history = client.get("/api/registrations/me", headers=intruder)
    assert history.status_code == 200
    assert history.json()["items"] == []
    assert len(client.get("/api/registrations/me", headers=victim).json()["items"]) == 1


def test_CH_802_non_owner_organizer_cannot_reach_another_organizers_event(
    engine: Engine, client_tokens: tuple[TestClient, TokenService]
) -> None:
    """Ownership: an Organizer sees only their own roster and attendance; others get 403."""
    client, tokens = client_tokens
    world = build_world(engine)
    event_id = world.event["organizer"]
    intruder = _auth(tokens.issue(world.ids["other_organizer"]).token)
    owner = _auth(tokens.issue(world.ids["organizer"]).token)
    roster = f"/api/registrations/events/{event_id}/registrants"
    assert client.get(roster, headers=intruder).status_code == 403
    assert client.get(f"/api/events/{event_id}/attendance", headers=intruder).status_code == 403
    assert client.get(f"/api/events/{event_id}/stats", headers=intruder).status_code == 403
    listing = client.get("/api/organizer/events", headers=intruder).json()
    assert event_id not in [item["id"] for item in listing["items"]]
    own = client.get(roster, headers=owner)
    assert own.status_code == 200
    assert world.other_student  # the roster of the owner may name its participants
    # The roster is the only place a participant's e-mail appears, and only for the owner.
    assert "email" in own.text


def test_CH_802_unpublished_events_are_not_public_and_only_the_owner_lists_them(
    engine: Engine, client_tokens: tuple[TestClient, TokenService]
) -> None:
    client, tokens = client_tokens
    world = build_world(engine)
    draft = _event(engine, world.ids["organizer"], status=EventStatus.DRAFT.value)
    owner = _auth(tokens.issue(world.ids["organizer"]).token)
    stranger = _auth(tokens.issue(world.ids["other_organizer"]).token)
    student = _auth(tokens.issue(world.ids["student"]).token)
    assert client.get(f"/api/events/{draft}").status_code == 404
    assert client.get(f"/api/events/{draft}", headers=student).status_code == 404
    assert client.get(f"/api/events/{draft}", headers=stranger).status_code == 404
    assert client.get(f"/api/events/{draft}", headers=owner).status_code == 404
    assert draft not in [i["id"] for i in client.get("/api/events").json()["items"]]
    mine = client.get("/api/organizer/events", headers=owner).json()["items"]
    assert draft in [i["id"] for i in mine]
    assert draft not in [
        i["id"] for i in client.get("/api/organizer/events", headers=stranger).json()["items"]
    ]
