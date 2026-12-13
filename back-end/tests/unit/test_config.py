import pytest
from pydantic import ValidationError

from app.core.config import SecuritySettings, Settings


def test_database_url_comes_from_environment_and_is_masked(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:secret-value@host/db")

    settings = Settings()

    assert settings.database_url.get_secret_value().endswith("@host/db")
    assert "secret-value" not in repr(settings)


@pytest.mark.parametrize("url", [None, "sqlite:///campushub.db"])
def test_missing_or_non_postgresql_url_is_rejected(
    monkeypatch: pytest.MonkeyPatch, url: str | None
) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    if url:
        monkeypatch.setenv("DATABASE_URL", url)

    with pytest.raises(ValidationError):
        Settings()


SECRET = "s" * 32


def _security_env(monkeypatch: pytest.MonkeyPatch, **values: str) -> None:
    for name in ("JWT_SECRET", "JWT_LIFETIME_MINUTES", "BCRYPT_ROUNDS"):
        monkeypatch.delenv(name, raising=False)
    for name, value in values.items():
        monkeypatch.setenv(name, value)


def test_security_settings_apply_the_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    _security_env(monkeypatch, JWT_SECRET=SECRET)

    settings = SecuritySettings()

    assert settings.jwt_lifetime_minutes == 60
    assert settings.bcrypt_rounds == 12
    assert settings.jwt_secret.get_secret_value() == SECRET


def test_a_missing_jwt_secret_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    _security_env(monkeypatch)

    with pytest.raises(ValidationError):
        SecuritySettings()


def test_a_jwt_secret_shorter_than_32_characters_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _security_env(monkeypatch, JWT_SECRET="s" * 31)

    with pytest.raises(ValidationError):
        SecuritySettings()


@pytest.mark.parametrize("minutes", ["0", "61", "-5", "abc"])
def test_a_token_lifetime_outside_1_to_60_minutes_is_rejected(
    monkeypatch: pytest.MonkeyPatch, minutes: str
) -> None:
    _security_env(monkeypatch, JWT_SECRET=SECRET, JWT_LIFETIME_MINUTES=minutes)

    with pytest.raises(ValidationError):
        SecuritySettings()


@pytest.mark.parametrize("minutes", ["1", "60"])
def test_the_lifetime_limits_are_accepted(monkeypatch: pytest.MonkeyPatch, minutes: str) -> None:
    _security_env(monkeypatch, JWT_SECRET=SECRET, JWT_LIFETIME_MINUTES=minutes)

    assert SecuritySettings().jwt_lifetime_minutes == int(minutes)


@pytest.mark.parametrize("rounds", ["9", "16", "0"])
def test_a_work_factor_outside_10_to_15_is_rejected(
    monkeypatch: pytest.MonkeyPatch, rounds: str
) -> None:
    _security_env(monkeypatch, JWT_SECRET=SECRET, BCRYPT_ROUNDS=rounds)

    with pytest.raises(ValidationError):
        SecuritySettings()


def test_the_jwt_secret_is_masked_in_repr_and_str(monkeypatch: pytest.MonkeyPatch) -> None:
    secret = "do-not-leak-this-secret-0123456789"  # noqa: S105
    _security_env(monkeypatch, JWT_SECRET=secret)

    settings = SecuritySettings()

    assert secret not in repr(settings)
    assert secret not in str(settings)


def test_database_settings_do_not_need_a_jwt_secret(monkeypatch: pytest.MonkeyPatch) -> None:
    _security_env(monkeypatch)
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@host/db")

    assert Settings().database_url.get_secret_value().endswith("@host/db")
