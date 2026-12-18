# ruff: noqa: S105, S106 (test passwords only)
"""Seed script (CH-010; PA2 FR-08, FR-52, D02, BR-17; PA3 §5.2.7)."""

from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, delete, func, select

from app.core.database import build_session_factory
from app.core.passwords import PasswordHasher
from app.core.store import SQLAlchemyStore
from app.events.tags import DEFAULT_TAGS
from app.models import EligibleStudent, Tag, User
from app.seed import SeedConfig, SeedConfigError, seed

HASHER = PasswordHasher(4)
ADMIN = {
    "SEED_ADMIN_EMAIL": " Admin@Demo.Campushub.Test ",
    "SEED_ADMIN_PASSWORD": "Adm1nPassw0rd",
}


@pytest.fixture
def store(engine: Engine) -> Iterator[SQLAlchemyStore]:
    with engine.begin() as db:
        db.execute(delete(User))
        db.execute(delete(Tag))
        db.execute(delete(EligibleStudent))
    yield SQLAlchemyStore(build_session_factory(engine))


def run(store: SQLAlchemyStore, env: dict[str, str]) -> None:
    seed(store, HASHER, SeedConfig.from_env(env))


def tag_names(engine: Engine) -> list[str]:
    with engine.connect() as db:
        return list(db.scalars(select(Tag.name).order_by(Tag.id)))


def users(engine: Engine) -> list[User]:
    with engine.connect() as db:
        return [User(**row._mapping) for row in db.execute(select(User).order_by(User.id))]


def count(engine: Engine, table: type) -> int:
    with engine.connect() as db:
        return int(db.scalar(select(func.count()).select_from(table)) or 0)


def test_the_ten_default_tags_are_seeded_from_the_events_list(
    engine: Engine, store: SQLAlchemyStore
) -> None:
    run(store, {})

    assert tag_names(engine) == list(DEFAULT_TAGS)
    assert len(DEFAULT_TAGS) == 10
    assert {"DRL", "Mandatory", "Business", "Study Abroad", "Scholarship"} <= set(tag_names(engine))


def test_running_the_seed_again_changes_nothing(engine: Engine, store: SQLAlchemyStore) -> None:
    env = {**ADMIN, "SEED_ELIGIBLE_MSSV": "20000001,20000002"}
    run(store, env)
    with engine.connect() as db:
        first = (db.execute(select(Tag.id, Tag.name)).all(), users(engine)[0].password_hash)

    run(store, env)
    run(store, env)

    with engine.connect() as db:
        assert db.execute(select(Tag.id, Tag.name)).all() == first[0]
    assert count(engine, Tag) == 10
    assert count(engine, User) == 1
    assert count(engine, EligibleStudent) == 2
    assert users(engine)[0].password_hash == first[1]


def test_an_existing_tag_is_matched_ignoring_case_and_spaces(
    engine: Engine, store: SQLAlchemyStore
) -> None:
    with engine.begin() as db:
        db.execute(Tag.__table__.insert().values(name=" drl "))

    run(store, {})

    assert count(engine, Tag) == 10
    assert tag_names(engine).count(" drl ") == 1
    assert "DRL" not in tag_names(engine)


def test_the_first_admin_is_created_from_the_environment(
    engine: Engine, store: SQLAlchemyStore
) -> None:
    run(store, ADMIN)

    (admin,) = users(engine)
    assert admin.email == "admin@demo.campushub.test"
    assert (admin.status, admin.admin_enabled) == ("Active", True)
    assert (admin.organizer_enabled, admin.mssv) == (False, None)
    assert HASHER.verify("Adm1nPassw0rd", admin.password_hash)
    assert "Adm1nPassw0rd" not in admin.password_hash


def test_an_existing_account_is_never_promoted_or_given_a_new_password(
    engine: Engine, store: SQLAlchemyStore
) -> None:
    with engine.begin() as db:
        db.execute(
            User.__table__.insert().values(
                email="admin@demo.campushub.test",
                full_name="Existing",
                password_hash=HASHER.hash("Other1234"),
            )
        )

    report = seed(store, HASHER, SeedConfig.from_env(ADMIN))

    (user,) = users(engine)
    assert user.admin_enabled is False
    assert user.full_name == "Existing"
    assert HASHER.verify("Other1234", user.password_hash)
    assert report.admin == "exists"


def test_without_admin_settings_only_the_tags_are_seeded(
    engine: Engine, store: SQLAlchemyStore
) -> None:
    report = seed(store, HASHER, SeedConfig.from_env({}))

    assert count(engine, User) == 0
    assert count(engine, Tag) == 10
    assert report.admin == "skipped"


@pytest.mark.parametrize(
    "env",
    [
        {"SEED_ADMIN_EMAIL": "admin@demo.campushub.test"},
        {"SEED_ADMIN_PASSWORD": "Adm1nPassw0rd"},
        {"SEED_ADMIN_EMAIL": "not-an-email", "SEED_ADMIN_PASSWORD": "Adm1nPassw0rd"},
        {"SEED_ADMIN_EMAIL": "admin@demo.campushub.test", "SEED_ADMIN_PASSWORD": "short1"},
        {"SEED_ADMIN_EMAIL": "admin@demo.campushub.test", "SEED_ADMIN_PASSWORD": "lettersonly"},
        {**ADMIN, "SEED_ELIGIBLE_MSSV": "20000001,,20000002"},
        {**ADMIN, "SEED_ELIGIBLE_MSSV": " "},
    ],
)
def test_a_bad_setting_stops_before_anything_is_written(
    engine: Engine, store: SQLAlchemyStore, env: dict[str, str]
) -> None:
    with pytest.raises(SeedConfigError) as caught:
        run(store, env)

    assert count(engine, Tag) == count(engine, User) == count(engine, EligibleStudent) == 0
    for secret in ("Adm1nPassw0rd", "short1", "lettersonly"):
        assert secret not in str(caught.value)


def test_sample_mssv_go_only_to_the_eligible_list(engine: Engine, store: SQLAlchemyStore) -> None:
    run(store, {**ADMIN, "SEED_ELIGIBLE_MSSV": " 20000001 , 20000001,20000011"})

    with engine.connect() as db:
        assert list(db.scalars(select(EligibleStudent.mssv).order_by(EligibleStudent.mssv))) == [
            "20000001",
            "20000011",
        ]
    assert [user.mssv for user in users(engine)] == [None]


def test_no_mssv_is_seeded_unless_asked(engine: Engine, store: SQLAlchemyStore) -> None:
    run(store, ADMIN)

    assert count(engine, EligibleStudent) == 0


def test_the_report_never_contains_the_password(store: SQLAlchemyStore) -> None:
    report = seed(store, HASHER, SeedConfig.from_env(ADMIN))

    assert "Adm1nPassw0rd" not in repr(report)
    assert "Adm1nPassw0rd" not in repr(SeedConfig.from_env(ADMIN))
