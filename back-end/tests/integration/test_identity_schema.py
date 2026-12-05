"""Migration 0001 and its constraints on real PostgreSQL (PA3 §5.2.2-5.2.6, §5.3.2)."""

from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import Connection, Engine, insert, inspect, text
from sqlalchemy.exc import IntegrityError

from alembic import command
from app.core.config import get_settings
from app.core.database import build_engine
from app.models import (
    Base,
    EligibleStudent,
    IdentityAction,
    OrganizerRequest,
    TokenRevocation,
    User,
)

BACKEND = Path(__file__).resolve().parents[2]
TABLES = {
    "eligible_students",
    "users",
    "organizer_requests",
    "identity_actions",
    "token_revocations",
}
NOW = datetime(2026, 1, 1, tzinfo=UTC)


@pytest.fixture(scope="module")
def alembic_config(database_url: str) -> Iterator[Config]:
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("DATABASE_URL", database_url)
        get_settings.cache_clear()
        config = Config(BACKEND / "alembic.ini")
        config.set_main_option("script_location", str(BACKEND / "alembic"))
        yield config
    get_settings.cache_clear()


@pytest.fixture(scope="module")
def engine(alembic_config: Config, database_url: str) -> Iterator[Engine]:
    command.upgrade(alembic_config, "head")
    engine = build_engine(database_url)
    yield engine
    engine.dispose()
    command.downgrade(alembic_config, "base")


@pytest.fixture
def db(engine: Engine) -> Iterator[Connection]:
    """A connection whose work is always rolled back."""
    with engine.connect() as connection:
        transaction = connection.begin()
        yield connection
        transaction.rollback()


def add_user(db: Connection, email: str = "a@example.com", **values: Any) -> int:
    row = {"email": email, "full_name": "A", "password_hash": "hash", **values}
    return int(db.execute(insert(User).values(**row).returning(User.id)).scalar_one())


def assert_rejected(db: Connection, constraint: str, statement: Any) -> None:
    savepoint = db.begin_nested()
    with pytest.raises(IntegrityError) as caught:
        db.execute(statement)
    savepoint.rollback()
    assert constraint in str(caught.value.orig)


def test_upgrade_then_downgrade_then_upgrade(alembic_config: Config, engine: Engine) -> None:
    assert set(inspect(engine).get_table_names()) >= TABLES

    command.downgrade(alembic_config, "base")
    assert not TABLES & set(inspect(engine).get_table_names())

    command.upgrade(alembic_config, "head")
    assert set(inspect(engine).get_table_names()) >= TABLES


def test_migration_matches_models(db: Connection) -> None:
    context = MigrationContext.configure(db, opts={"compare_type": True})

    assert compare_metadata(context, Base.metadata) == []


def test_public_signup_defaults(db: Connection) -> None:
    add_user(db)

    row = db.execute(
        text("SELECT status, mssv, organizer_enabled, admin_enabled, created_at FROM users")
    ).one()

    assert row[:4] == ("Active", None, False, False)
    assert row.created_at.tzinfo is not None


@pytest.mark.parametrize("mssv", ["", "  ", " 24127233", "24127233\n", "\t"])
def test_mssv_must_be_trimmed_and_nonblank(db: Connection, mssv: str) -> None:
    assert_rejected(db, "mssv_trimmed", insert(EligibleStudent).values(mssv=mssv))


@pytest.mark.parametrize(
    ("values", "constraint"),
    [
        ({"email": "A@example.com"}, "email_normalized"),
        ({"email": " a@example.com"}, "email_normalized"),
        ({"email": ""}, "email_normalized"),
        ({"full_name": " \t"}, "full_name_nonblank"),
        ({"password_hash": ""}, "password_hash_nonblank"),
        ({"status": "Banned"}, "ck_users_status"),
        ({"mssv": "99999999"}, "fk_users_mssv"),
    ],
)
def test_invalid_user_is_rejected(db: Connection, values: dict[str, str], constraint: str) -> None:
    row = {"email": "a@example.com", "full_name": "A", "password_hash": "hash", **values}

    assert_rejected(db, constraint, insert(User).values(**row))


def test_email_and_mssv_are_unique(db: Connection) -> None:
    db.execute(insert(EligibleStudent).values(mssv="24127233"))
    add_user(db, mssv="24127233")
    row = {"full_name": "B", "password_hash": "hash"}

    assert_rejected(db, "uq_users_email", insert(User).values(email="a@example.com", **row))
    assert_rejected(
        db, "uq_users_mssv", insert(User).values(email="b@example.com", mssv="24127233", **row)
    )


def test_only_one_pending_organizer_request_per_applicant(db: Connection) -> None:
    applicant = add_user(db)
    admin = add_user(db, "admin@example.com")
    decided = {"decided_by": admin, "decision_note": "ok", "decided_at": NOW}
    request = insert(OrganizerRequest).values(applicant_id=applicant)

    db.execute(request.values(status="Rejected", **decided))
    db.execute(request)

    assert_rejected(db, "uq_organizer_requests_pending", request)


@pytest.mark.parametrize(
    "values",
    [
        {"status": "Approved"},
        {"status": "Rejected", "decision_note": " ", "decided_at": NOW},
        {"status": "Pending", "decision_note": "early"},
    ],
)
def test_organizer_decision_must_be_complete(db: Connection, values: dict[str, Any]) -> None:
    applicant = add_user(db)
    if values["status"] == "Rejected":
        values = {**values, "decided_by": applicant}

    assert_rejected(
        db,
        "decision_complete",
        insert(OrganizerRequest).values(applicant_id=applicant, **values),
    )


@pytest.mark.parametrize(
    ("values", "constraint"),
    [
        ({"request_note": "  "}, "request_note_nonblank"),
        ({"status": "Cancelled"}, "ck_organizer_requests"),
        ({"applicant_id": -1}, "fk_organizer_requests_applicant_id"),
    ],
)
def test_invalid_organizer_request_is_rejected(
    db: Connection, values: dict[str, Any], constraint: str
) -> None:
    row = {"applicant_id": add_user(db), **values}

    assert_rejected(db, constraint, insert(OrganizerRequest).values(**row))


@pytest.mark.parametrize(
    ("values", "constraint"),
    [
        ({"note": ""}, "note_nonblank"),
        ({"before_status": "x"}, "before_status"),
        ({"after_status": "x"}, "after_status"),
        ({"target_user_id": -1}, "fk_identity_actions_target_user_id"),
    ],
)
def test_invalid_identity_action_is_rejected(
    db: Connection, values: dict[str, Any], constraint: str
) -> None:
    user = add_user(db)
    row = {
        "admin_id": user,
        "target_user_id": user,
        "note": "grant",
        "before_organizer": False,
        "after_organizer": True,
        "before_admin": False,
        "after_admin": False,
        "before_status": "Active",
        "after_status": "Active",
        **values,
    }

    assert_rejected(db, constraint, insert(IdentityAction).values(**row))


def test_token_can_be_revoked_once(db: Connection) -> None:
    user = add_user(db)
    revocation = insert(TokenRevocation).values(token_id="jti-1", user_id=user, expires_at=NOW)  # noqa: S106
    db.execute(revocation)

    assert_rejected(db, "pk_token_revocations", revocation)
    assert_rejected(db, "token_id_nonblank", revocation.values(token_id=" "))  # noqa: S106
