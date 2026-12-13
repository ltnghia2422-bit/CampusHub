from datetime import datetime, timedelta
from typing import Any

import jwt
import pytest
from pydantic import SecretStr

from app.core.clock import APP_TIMEZONE, FixedClock
from app.core.config import get_security_settings
from app.core.errors import UnauthorizedError
from app.core.tokens import InvalidTokenError, TokenService, get_token_service

SECRET = SecretStr(
    "unit-test-signing-secret-0123456789-abcdefghijklmnop"
)  # 48+ chars: no PyJWT warning
NOW = datetime(2030, 1, 10, 9, 0, 0, tzinfo=APP_TIMEZONE)


def make(clock: FixedClock | None = None, lifetime: timedelta | None = None) -> TokenService:
    clock = clock or FixedClock(NOW)
    if lifetime is None:
        return TokenService(SECRET, clock)
    return TokenService(SECRET, clock, lifetime)


def _payload() -> dict[str, Any]:
    now = int(NOW.timestamp())
    return {"sub": "7", "jti": "x", "iat": now, "exp": now + 60}


def forge(**changes: Any) -> str:
    """A token signed with the real secret, for claims the service itself would never issue."""
    now = int(NOW.timestamp())
    payload: dict[str, Any] = {"sub": "7", "jti": "forged-id", "iat": now, "exp": now + 1800}
    payload.update(changes)
    payload = {key: value for key, value in payload.items() if value is not None}
    return jwt.encode(payload, SECRET.get_secret_value(), algorithm="HS256")


def test_an_issued_token_decodes_to_its_claims() -> None:
    service = make()

    issued = service.issue(42)
    claims = service.decode(issued.token)

    assert claims == issued.claims
    assert claims.user_id == 42
    assert claims.issued_at == NOW
    assert claims.expires_at == NOW + timedelta(minutes=60)


def test_every_token_gets_its_own_unique_id() -> None:
    service = make()

    ids = {service.issue(1).claims.token_id for _ in range(20)}

    assert len(ids) == 20


def test_claims_carry_identity_and_time_only_no_permissions() -> None:
    issued = make().issue(42)

    payload = jwt.decode(issued.token, options={"verify_signature": False})

    assert set(payload) == {"sub", "jti", "iat", "exp"}
    assert payload["sub"] == "42"


def test_the_default_lifetime_is_60_minutes() -> None:
    claims = make().issue(1).claims

    assert claims.expires_at - claims.issued_at == timedelta(minutes=60)


def test_instants_are_whole_seconds_in_the_application_time_zone() -> None:
    clock = FixedClock(NOW.replace(microsecond=750_000))

    claims = make(clock).issue(1).claims

    assert claims.issued_at == NOW
    assert claims.issued_at.tzinfo is not None
    assert claims.issued_at.utcoffset() == timedelta(hours=7)


def test_a_token_is_valid_until_the_second_before_it_expires() -> None:
    clock = FixedClock(NOW)
    service = make(clock)
    issued = service.issue(1)

    clock.set(NOW + timedelta(minutes=60) - timedelta(seconds=1))

    assert service.decode(issued.token) == issued.claims


@pytest.mark.parametrize("seconds", [0, 1, 3600])
def test_a_token_is_expired_from_its_expiry_instant_on(seconds: int) -> None:
    clock = FixedClock(NOW)
    service = make(clock)
    token = service.issue(1).token

    clock.set(NOW + timedelta(minutes=60) + timedelta(seconds=seconds))

    with pytest.raises(InvalidTokenError):
        service.decode(token)


def test_time_comes_from_the_injected_clock_not_the_wall_clock() -> None:
    # 2030 is in the future for the wall clock; PyJWT would refuse such an "iat" on its own.
    service = make(FixedClock(NOW))

    assert service.decode(service.issue(1).token).user_id == 1


def test_a_token_signed_with_another_secret_is_rejected() -> None:
    other = TokenService(SecretStr("another-signing-secret-0123456789ab"), FixedClock(NOW))

    with pytest.raises(InvalidTokenError):
        make().decode(other.issue(1).token)


def test_a_token_with_a_modified_payload_is_rejected() -> None:
    service = make()
    header, _, signature = service.issue(1).token.split(".")
    forged_payload = forge(sub="99").split(".")[1]

    with pytest.raises(InvalidTokenError):
        service.decode(f"{header}.{forged_payload}.{signature}")


@pytest.mark.parametrize("token", ["", "abc", "a.b.c", "a.b", "..", "x" * 300])
def test_garbage_is_rejected(token: str) -> None:
    with pytest.raises(InvalidTokenError):
        make().decode(token)


def test_an_unsigned_token_is_rejected() -> None:
    payload = _payload()
    token = jwt.encode(payload, key="", algorithm="none")

    with pytest.raises(InvalidTokenError):
        make().decode(token)


def test_another_signing_algorithm_is_rejected_even_with_the_right_secret() -> None:
    payload = _payload()
    token = jwt.encode(payload, SECRET.get_secret_value(), algorithm="HS384")

    with pytest.raises(InvalidTokenError):
        make().decode(token)


@pytest.mark.parametrize("claim", ["sub", "jti", "iat", "exp"])
def test_a_token_missing_a_required_claim_is_rejected(claim: str) -> None:
    with pytest.raises(InvalidTokenError):
        make().decode(forge(**{claim: None}))


def test_a_lifetime_of_exactly_60_minutes_is_accepted() -> None:
    now = int(NOW.timestamp())

    assert make().decode(forge(iat=now, exp=now + 3600)).token_id == "forged-id"  # noqa: S105


def test_a_lifetime_over_60_minutes_is_rejected() -> None:
    now = int(NOW.timestamp())

    with pytest.raises(InvalidTokenError):
        make().decode(forge(iat=now, exp=now + 3601))


@pytest.mark.parametrize("offset", [0, -1])
def test_a_token_that_expires_no_later_than_it_was_issued_is_rejected(offset: int) -> None:
    now = int(NOW.timestamp())

    with pytest.raises(InvalidTokenError):
        make().decode(forge(iat=now, exp=now + offset))


def test_a_token_issued_in_the_future_is_rejected() -> None:
    now = int(NOW.timestamp())

    with pytest.raises(InvalidTokenError):
        make().decode(forge(iat=now + 60, exp=now + 120))


@pytest.mark.parametrize(
    "claims",
    [
        {"sub": "abc"},
        {"sub": "0"},
        {"sub": "-3"},
        {"sub": "007"},
        {"sub": "+7"},
        {"sub": "\u0667"},  # an Arabic-Indic seven
        {"sub": 7},
        {"jti": ""},
        {"jti": "  "},
        {"jti": 5},
        {"exp": "9999999999"},
        {"exp": 1.5},
        {"exp": True},
        {"iat": "1"},
        {"exp": 10**30},
    ],
)
def test_claims_of_the_wrong_shape_are_rejected(claims: dict[str, Any]) -> None:
    with pytest.raises(InvalidTokenError):
        make().decode(forge(**claims))


def test_every_failure_gives_the_same_generic_error() -> None:
    now = int(NOW.timestamp())
    tokens = ["garbage", forge(exp=now - 1000, iat=now - 2000), forge(jti=None)]
    errors = []
    for token in tokens:
        with pytest.raises(InvalidTokenError) as caught:
            make().decode(token)
        errors.append(caught.value)

    assert {(e.message, e.code, e.status_code) for e in errors} == {
        ("Invalid or expired token.", "invalid_token", 401)
    }
    assert all(isinstance(e, UnauthorizedError) for e in errors)


def test_the_error_message_never_contains_the_token() -> None:
    token = forge(jti=None)

    with pytest.raises(InvalidTokenError) as caught:
        make().decode(token)

    assert token not in caught.value.message
    assert token not in str(caught.value)


@pytest.mark.parametrize(
    "lifetime",
    [timedelta(0), timedelta(seconds=-1), timedelta(minutes=61), timedelta(milliseconds=1500)],
)
def test_a_lifetime_outside_1_second_to_60_minutes_is_refused(lifetime: timedelta) -> None:
    with pytest.raises(ValueError, match="lifetime"):
        make(lifetime=lifetime)


def test_a_shorter_lifetime_is_honoured() -> None:
    claims = make(lifetime=timedelta(minutes=15)).issue(1).claims

    assert claims.expires_at - claims.issued_at == timedelta(minutes=15)


def test_a_short_secret_is_refused() -> None:
    with pytest.raises(ValueError, match="characters"):
        TokenService(SecretStr("x" * 31), FixedClock(NOW))


def test_the_secret_does_not_leak_through_repr_or_str() -> None:
    service = make()

    assert SECRET.get_secret_value() not in repr(service)
    assert SECRET.get_secret_value() not in str(service)
    assert SECRET.get_secret_value() not in repr(vars(service))


def test_get_token_service_uses_the_security_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("JWT_SECRET", "w" * 32)
    monkeypatch.setenv("JWT_LIFETIME_MINUTES", "30")
    get_security_settings.cache_clear()
    try:
        service = get_token_service(FixedClock(NOW))
        claims = service.issue(5).claims
    finally:
        get_security_settings.cache_clear()

    assert claims.expires_at - claims.issued_at == timedelta(minutes=30)
