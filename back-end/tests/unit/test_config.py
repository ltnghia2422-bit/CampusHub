import pytest
from pydantic import ValidationError

from app.core.config import Settings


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
