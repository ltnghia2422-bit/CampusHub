"""One-off data seed (PA2 FR-08, FR-52, D02, BR-17; PA3 §5.2.7): ``python -m app.seed``.

Loads the 10 default tags, the first Admin and, only when asked, a list of eligible MSSV.
Every step is idempotent, so the script can run again after each deploy. All of it happens in
one transaction: a bad setting stops the script before anything is written.

Settings (environment variables, see ``.env.example``):

- ``SEED_ADMIN_EMAIL`` and ``SEED_ADMIN_PASSWORD``: both or neither. The password must meet
  BR-18. ``SEED_ADMIN_FULL_NAME`` is optional.
- ``SEED_ELIGIBLE_MSSV``: comma-separated MSSV written to ``eligible_students`` only. Unset by
  default, so a production database never receives sample students.

An account that already has the Admin email is left exactly as it is: no promotion, no new
password. This tool is not a request handler, so it talks to the tables directly instead of
going through the module services.
"""

import os
import re
import sys
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Literal

from pydantic import SecretStr
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.core.database import get_store
from app.core.passwords import PasswordHasher, get_password_hasher, password_profile_errors
from app.core.store import TransactionalStore, Tx, transaction
from app.events.tags import DEFAULT_TAGS
from app.models import EligibleStudent, Tag, User

DEFAULT_ADMIN_NAME = "Administrator"
_EMAIL = re.compile(r"[^@\s]+@[^@\s.]+(\.[^@\s.]+)+")


class SeedConfigError(ValueError):
    """A seed setting is missing or invalid. Messages never contain the password."""


@dataclass(frozen=True)
class SeedConfig:
    admin_email: str | None = None
    admin_full_name: str = DEFAULT_ADMIN_NAME
    admin_password: SecretStr | None = field(default=None, repr=False)
    eligible_mssv: tuple[str, ...] = ()

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> "SeedConfig":
        email = (env.get("SEED_ADMIN_EMAIL") or "").strip().lower()
        password = env.get("SEED_ADMIN_PASSWORD") or ""
        if bool(email) != bool(password):
            raise SeedConfigError("Set both SEED_ADMIN_EMAIL and SEED_ADMIN_PASSWORD, or neither.")
        if email:
            if not _EMAIL.fullmatch(email):
                raise SeedConfigError("SEED_ADMIN_EMAIL is not a valid email address.")
            problems = password_profile_errors(password)
            if problems:
                raise SeedConfigError(
                    "SEED_ADMIN_PASSWORD is not acceptable: " + " ".join(problems)
                )
        name = (env.get("SEED_ADMIN_FULL_NAME") or "").strip() or DEFAULT_ADMIN_NAME
        return cls(
            email or None,
            name,
            SecretStr(password) if email else None,
            _mssv_list(env.get("SEED_ELIGIBLE_MSSV")),
        )


def _mssv_list(raw: str | None) -> tuple[str, ...]:
    if raw is None:
        return ()
    items = [item.strip() for item in raw.split(",")]
    if not all(items):
        raise SeedConfigError("SEED_ELIGIBLE_MSSV has an empty entry.")
    return tuple(dict.fromkeys(items))


@dataclass(frozen=True)
class SeedReport:
    tags_added: int
    admin: Literal["created", "exists", "skipped"]
    mssv_added: int


def _seed_tags(tx: Tx) -> int:
    # No conflict target: any unique violation, including `uq_tags_normalized_name` (case and
    # surrounding spaces ignored), means the tag is already there.
    added = 0
    for name in DEFAULT_TAGS:
        statement = pg_insert(Tag).values(name=name).on_conflict_do_nothing().returning(Tag.id)
        added += tx.session.scalar(statement) is not None
    return added


def _seed_admin(tx: Tx, hasher: PasswordHasher, config: SeedConfig) -> Literal["created", "exists"]:
    assert config.admin_email is not None and config.admin_password is not None  # noqa: S101
    # Lock-free on purpose: the unique email index decides a race between two runs.
    statement = (
        pg_insert(User)
        .values(
            email=config.admin_email,
            full_name=config.admin_full_name,
            password_hash=hasher.hash(config.admin_password.get_secret_value()),
            admin_enabled=True,
        )
        .on_conflict_do_nothing(index_elements=[User.email])
        .returning(User.id)
    )
    return "created" if tx.session.scalar(statement) is not None else "exists"


def _seed_mssv(tx: Tx, mssv: tuple[str, ...]) -> int:
    if not mssv:
        return 0
    statement = (
        pg_insert(EligibleStudent)
        .values([{"mssv": value} for value in mssv])
        .on_conflict_do_nothing(index_elements=[EligibleStudent.mssv])
        .returning(EligibleStudent.mssv)
    )
    return len(tx.session.scalars(statement).all())


def seed(store: TransactionalStore[Tx], hasher: PasswordHasher, config: SeedConfig) -> SeedReport:
    with transaction(store) as tx:
        tags = _seed_tags(tx)
        admin = "skipped" if config.admin_email is None else _seed_admin(tx, hasher, config)
        mssv = _seed_mssv(tx, config.eligible_mssv)
    return SeedReport(tags, admin, mssv)


def main() -> int:
    try:
        config = SeedConfig.from_env(os.environ)
    except SeedConfigError as error:
        print(f"Seed stopped, nothing was written: {error}", file=sys.stderr)  # noqa: T201
        return 2
    report = seed(get_store(), get_password_hasher(), config)
    print(  # noqa: T201
        f"Seed done: tags added {report.tags_added}, admin {report.admin}, "
        f"eligible MSSV added {report.mssv_added}."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
