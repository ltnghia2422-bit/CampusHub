"""Application settings, read only from environment variables."""

from functools import lru_cache
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings

# HS256 needs a key at least as long as its 256-bit digest (RFC 7518 §3.2).
MIN_JWT_SECRET_LENGTH = 32
# PA2 FR-03 and NFR-04: a session token is valid for at most 60 minutes.
MAX_JWT_LIFETIME_MINUTES = 60


# Per worker, including temporary overflow connections.
MAX_POOL_CONNECTIONS = 15


class Settings(BaseSettings):
    database_url: SecretStr
    db_pool_size: int = Field(default=5, ge=1, le=MAX_POOL_CONNECTIONS)

    @field_validator("database_url")
    @classmethod
    def require_postgresql(cls, value: SecretStr) -> SecretStr:
        if not value.get_secret_value().startswith("postgresql"):
            raise ValueError("DATABASE_URL must be a PostgreSQL URL")
        return value


class SecuritySettings(BaseSettings):
    """Credentials and token settings, kept apart from `Settings` so that tools that only need
    the database (Alembic, database tests) do not have to provide a signing secret."""

    jwt_secret: SecretStr
    jwt_lifetime_minutes: int = Field(
        default=MAX_JWT_LIFETIME_MINUTES, ge=1, le=MAX_JWT_LIFETIME_MINUTES
    )
    bcrypt_rounds: int = Field(default=12, ge=10, le=15)

    @field_validator("jwt_secret")
    @classmethod
    def require_long_secret(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value()) < MIN_JWT_SECRET_LENGTH:
            raise ValueError(f"JWT_SECRET must have at least {MIN_JWT_SECRET_LENGTH} characters")
        return value


class CorsSettings(BaseSettings):
    """Browser origins allowed to call the API (PA3 §3.5; Lead's decision on #67).

    `CORS_ALLOW_ORIGINS` is a comma-separated list of exact origins. A wildcard is refused.
    """

    cors_allow_origins: str = "http://localhost:5173"

    @property
    def origins(self) -> list[str]:
        return [item.strip() for item in self.cors_allow_origins.split(",") if item.strip()]

    @field_validator("cors_allow_origins")
    @classmethod
    def require_exact_origins(cls, value: str) -> str:
        origins = [item.strip() for item in value.split(",") if item.strip()]
        if not origins:
            raise ValueError("CORS_ALLOW_ORIGINS must name at least one origin")
        for origin in origins:
            parts = urlsplit(origin)
            exact = (
                parts.scheme in ("http", "https")
                and bool(parts.hostname)
                and "*" not in origin
                and parts.path == ""
                and not parts.query
                and not parts.fragment
            )
            if not exact:
                raise ValueError(f"CORS_ALLOW_ORIGINS has an invalid origin: {origin!r}")
        return value


@lru_cache
def get_settings() -> Settings:
    """Load once, on first use, so that importing the app needs no environment."""
    return Settings()


@lru_cache
def get_security_settings() -> SecuritySettings:
    """Load once, on first use. A missing or weak JWT_SECRET fails here, not at import."""
    return SecuritySettings()
