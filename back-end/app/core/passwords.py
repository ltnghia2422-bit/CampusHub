"""Password hashing and the password profile (PA2 NFR-05, BR-18; PA3 CMP-02, ADR-003).

Stored form: ``bcrypt(base64(sha256(NFKC(password))))``. The SHA-256 step keeps bcrypt's input at
44 bytes, so a 64-character password in any script never meets bcrypt's 72-byte limit (bcrypt 5
raises ``ValueError`` above it) and never contains a NUL byte. Changing any step of this scheme
invalidates every stored hash, so it needs a migration.

This module needs no database. Whether an account exists or is Active is decided by ``auth/``.
"""

import base64
import hashlib
import secrets
import unicodedata
from functools import cached_property, lru_cache

import bcrypt

from app.core.config import get_security_settings

MIN_LENGTH = 8
MAX_LENGTH = 64

_BCRYPT_MIN_ROUNDS = 4
_BCRYPT_MAX_ROUNDS = 31
_DIGITS = frozenset("0123456789")
# Cc: control characters (includes NUL, tab, newline). Cs: lone surrogates, which UTF-8 rejects.
_FORBIDDEN_CATEGORIES = frozenset({"Cc", "Cs"})


def normalize_password(password: str) -> str:
    """Unicode NFKC, so that visually identical input compares equal."""
    return unicodedata.normalize("NFKC", password)


def password_profile_errors(password: str) -> list[str]:
    """Return why `password` breaks the BR-18 profile; an empty list means it is acceptable.

    Length is counted in characters after normalization. Whitespace is kept as typed.
    """
    normalized = normalize_password(password)
    errors: list[str] = []
    if not MIN_LENGTH <= len(normalized) <= MAX_LENGTH:
        errors.append(f"Password must have {MIN_LENGTH} to {MAX_LENGTH} characters.")
    if any(unicodedata.category(char) in _FORBIDDEN_CATEGORIES for char in normalized):
        errors.append("Password must not contain control characters.")
    if not any(char.isalpha() for char in normalized):
        errors.append("Password must contain at least one letter.")
    if not any(char in _DIGITS for char in normalized):
        errors.append("Password must contain at least one digit (0-9).")
    return errors


def _prepare(password: str) -> bytes:
    digest = hashlib.sha256(normalize_password(password).encode("utf-8")).digest()
    return base64.b64encode(digest)


class PasswordHasher:
    def __init__(self, rounds: int) -> None:
        if not _BCRYPT_MIN_ROUNDS <= rounds <= _BCRYPT_MAX_ROUNDS:
            raise ValueError(
                f"bcrypt rounds must be between {_BCRYPT_MIN_ROUNDS} and {_BCRYPT_MAX_ROUNDS}"
            )
        self._rounds = rounds

    def __repr__(self) -> str:
        return f"PasswordHasher(rounds={self._rounds})"

    def hash(self, password: str) -> str:
        """Hash an already validated password (see `password_profile_errors`)."""
        salt = bcrypt.gensalt(rounds=self._rounds)
        return bcrypt.hashpw(_prepare(password), salt).decode("ascii")

    def verify(self, password: str, password_hash: str) -> bool:
        """True only if `password` matches `password_hash`.

        A stored value that is not a bcrypt hash, or a password that cannot be encoded as UTF-8,
        never matches. Both make bcrypt or the encoder raise ValueError.
        """
        try:
            return bcrypt.checkpw(_prepare(password), password_hash.encode("utf-8"))
        except ValueError:
            return False

    @cached_property
    def dummy_hash(self) -> str:
        """A hash of a random secret at this hasher's cost.

        `auth/` verifies against it when the email is unknown, so that login takes about as long
        whether or not the account exists.
        """
        return self.hash(secrets.token_urlsafe(32))


@lru_cache
def get_password_hasher() -> PasswordHasher:
    """FastAPI dependency; one hasher per process, with the configured work factor."""
    return PasswordHasher(get_security_settings().bcrypt_rounds)
