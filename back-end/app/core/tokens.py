"""Signed session tokens (PA2 FR-03, FR-05, NFR-04; PA3 CMP-02, ADR-003).

A token proves only who the caller is and until when. Account status, MSSV and Organizer/Admin
permissions are never put in it: they are read again from the database on every protected
request. That, and the check against `token_revocations`, belong to `auth/`, which calls
`TokenService.decode` first. This module needs no database.

All time checks use the injected `Clock` (PA2 BR-13). PyJWT's own time checks are turned off
because it would compare against the wall clock instead.
"""

import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Annotated, Any

import jwt
from fastapi import Depends
from pydantic import SecretStr

from app.core.clock import APP_TIMEZONE, Clock, get_clock
from app.core.config import (
    MAX_JWT_LIFETIME_MINUTES,
    MIN_JWT_SECRET_LENGTH,
    get_security_settings,
)
from app.core.errors import UnauthorizedError

ALGORITHM = "HS256"
MAX_LIFETIME = timedelta(minutes=MAX_JWT_LIFETIME_MINUTES)
_REQUIRED_CLAIMS = ["sub", "jti", "iat", "exp"]


class InvalidTokenError(UnauthorizedError):
    """Every way a token can fail, with one message so the client learns nothing about which."""

    code = "invalid_token"

    def __init__(self) -> None:
        super().__init__("Invalid or expired token.")


@dataclass(frozen=True, slots=True)
class TokenClaims:
    user_id: int
    token_id: str
    issued_at: datetime
    expires_at: datetime


@dataclass(frozen=True, slots=True)
class IssuedToken:
    token: str
    claims: TokenClaims


def _instant(timestamp: int) -> datetime:
    return datetime.fromtimestamp(timestamp, tz=APP_TIMEZONE)


def _whole_number(value: object) -> int:
    # bool is an int subclass, but never a valid timestamp.
    if not isinstance(value, int) or isinstance(value, bool):
        raise InvalidTokenError
    return value


def _user_id(value: object) -> int:
    # Canonical decimal only, so that "007", "+7" and non-ASCII digits are not accepted.
    if not isinstance(value, str) or not (value.isascii() and value.isdecimal()):
        raise InvalidTokenError
    user_id = int(value)
    if user_id < 1 or str(user_id) != value:
        raise InvalidTokenError
    return user_id


def _token_id(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InvalidTokenError
    return value


class TokenService:
    def __init__(self, secret: SecretStr, clock: Clock, lifetime: timedelta = MAX_LIFETIME) -> None:
        if len(secret.get_secret_value()) < MIN_JWT_SECRET_LENGTH:
            raise ValueError(f"The signing secret needs {MIN_JWT_SECRET_LENGTH}+ characters")
        if not timedelta(seconds=1) <= lifetime <= MAX_LIFETIME:
            raise ValueError(f"Token lifetime must be between 1 second and {MAX_LIFETIME}")
        if lifetime % timedelta(seconds=1):
            raise ValueError("Token lifetime must be a whole number of seconds")
        self._secret = secret
        self._clock = clock
        self._lifetime = lifetime

    def __repr__(self) -> str:
        return f"TokenService(lifetime={self._lifetime!r})"

    def issue(self, user_id: int) -> IssuedToken:
        issued_at = int(self._clock.now().timestamp())
        expires_at = issued_at + int(self._lifetime.total_seconds())
        token_id = uuid.uuid4().hex
        payload: dict[str, Any] = {
            "sub": str(user_id),
            "jti": token_id,
            "iat": issued_at,
            "exp": expires_at,
        }
        token = jwt.encode(payload, self._secret.get_secret_value(), algorithm=ALGORITHM)
        claims = TokenClaims(user_id, token_id, _instant(issued_at), _instant(expires_at))
        return IssuedToken(token, claims)

    def decode(self, token: str) -> TokenClaims:
        """Return the claims of a genuine, unexpired token; raise `InvalidTokenError` otherwise.

        Revocation and the current state of the account are not checked here.
        """
        try:
            payload = jwt.decode(
                token,
                self._secret.get_secret_value(),
                algorithms=[ALGORITHM],
                options={
                    "require": _REQUIRED_CLAIMS,
                    "verify_exp": False,
                    "verify_iat": False,
                    "verify_nbf": False,
                },
            )
        except jwt.PyJWTError:
            raise InvalidTokenError from None

        user_id = _user_id(payload["sub"])
        token_id = _token_id(payload["jti"])
        issued_at = _whole_number(payload["iat"])
        expires_at = _whole_number(payload["exp"])
        if not 0 < expires_at - issued_at <= MAX_LIFETIME.total_seconds():
            raise InvalidTokenError
        try:
            claims = TokenClaims(user_id, token_id, _instant(issued_at), _instant(expires_at))
        except (OverflowError, OSError, ValueError):
            raise InvalidTokenError from None

        now = self._clock.now()
        if claims.issued_at > now or now >= claims.expires_at:
            raise InvalidTokenError
        return claims


def get_token_service(clock: Annotated[Clock, Depends(get_clock)]) -> TokenService:
    """FastAPI dependency; the lifetime and secret come from the security settings."""
    settings = get_security_settings()
    return TokenService(
        settings.jwt_secret, clock, timedelta(minutes=settings.jwt_lifetime_minutes)
    )
