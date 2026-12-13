import pytest

from app.core.config import get_security_settings
from app.core.passwords import (
    PasswordHasher,
    get_password_hasher,
    normalize_password,
    password_profile_errors,
)

# Cost 4 is bcrypt's minimum: it keeps the tests fast. Production code reads BCRYPT_ROUNDS.
hasher = PasswordHasher(rounds=4)


def test_a_hashed_password_verifies() -> None:
    assert hasher.verify("correct-horse-1", hasher.hash("correct-horse-1"))


def test_a_wrong_password_does_not_verify() -> None:
    assert not hasher.verify("correct-horse-2", hasher.hash("correct-horse-1"))


def test_the_same_password_gets_a_different_salt_each_time() -> None:
    assert hasher.hash("correct-horse-1") != hasher.hash("correct-horse-1")


def test_the_stored_value_is_a_bcrypt_hash_with_the_requested_cost() -> None:
    assert hasher.hash("correct-horse-1").startswith("$2b$04$")


@pytest.mark.parametrize("stored", ["", "not-a-hash", "$2b$04$too-short", "$2b$99$" + "a" * 53])
def test_a_value_that_is_not_a_bcrypt_hash_never_verifies(stored: str) -> None:
    assert not hasher.verify("correct-horse-1", stored)


def test_a_64_character_password_beyond_bcrypts_72_bytes_is_supported() -> None:
    password = "语" * 63 + "1"  # 64 characters, 190 bytes in UTF-8

    assert password_profile_errors(password) == []
    assert hasher.verify(password, hasher.hash(password))


def test_a_long_password_is_checked_in_full() -> None:
    first = "a" * 70 + "1"
    second = "a" * 70 + "2"

    assert not hasher.verify(second, hasher.hash(first))


def test_equivalent_unicode_forms_are_the_same_password() -> None:
    composed = "caf\u00e9-pass1"
    decomposed = "cafe\u0301-pass1"

    assert composed != decomposed
    assert hasher.verify(decomposed, hasher.hash(composed))


def test_a_password_that_cannot_be_encoded_never_verifies() -> None:
    assert not hasher.verify("\ud800abcdefg1", hasher.hash("correct-horse-1"))


def test_surrounding_spaces_are_part_of_the_password() -> None:
    stored = hasher.hash("  correct-horse-1  ")

    assert hasher.verify("  correct-horse-1  ", stored)
    assert not hasher.verify("correct-horse-1", stored)


def test_normalize_password_applies_nfkc() -> None:
    assert normalize_password("\ufb01") == "fi"  # the "fi" ligature


@pytest.mark.parametrize("rounds", [3, 32])
def test_rounds_outside_bcrypts_range_are_rejected(rounds: int) -> None:
    with pytest.raises(ValueError, match="rounds"):
        PasswordHasher(rounds=rounds)


def test_the_dummy_hash_is_a_valid_hash_at_the_same_cost_and_stays_the_same() -> None:
    assert hasher.dummy_hash.startswith("$2b$04$")
    assert hasher.dummy_hash == hasher.dummy_hash
    assert not hasher.verify("correct-horse-1", hasher.dummy_hash)


def test_the_repr_does_not_expose_hashes() -> None:
    assert hasher.dummy_hash not in repr(hasher)
    assert repr(hasher) == "PasswordHasher(rounds=4)"


@pytest.mark.parametrize("password", ["abcdefg1", "a" * 63 + "1", "mật-khẩu-1", "  abcdef1  "])
def test_profile_accepts_valid_passwords_including_the_length_limits(password: str) -> None:
    assert password_profile_errors(password) == []


@pytest.mark.parametrize("password", ["", "abcde1", "abcdef1", "a" * 64 + "1"])
def test_profile_rejects_lengths_outside_8_to_64(password: str) -> None:
    errors = password_profile_errors(password)

    assert any("8 to 64 characters" in error for error in errors)


def test_profile_counts_characters_after_normalization() -> None:
    # Each ligature becomes two characters: 31 + 1 digit is 63, 32 + 1 digit is 65.
    assert password_profile_errors("\ufb01" * 31 + "1") == []
    assert password_profile_errors("\ufb01" * 32 + "1") != []


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        ("12345678", "at least one letter"),
        ("abcdefgh", "at least one digit"),
        ("abcdefgh\u0663", "at least one digit"),  # an Arabic-Indic digit is not 0-9
        ("!@#$%^&*()", "at least one letter"),
    ],
)
def test_profile_requires_a_letter_and_an_ascii_digit(password: str, expected: str) -> None:
    errors = password_profile_errors(password)

    assert any(expected in error for error in errors)


@pytest.mark.parametrize("password", ["abcdefg1\x00", "abcd\tefg1", "abcdefg1\n", "abcdefg1\x7f"])
def test_profile_rejects_control_characters(password: str) -> None:
    errors = password_profile_errors(password)

    assert any("control characters" in error for error in errors)


def test_profile_rejects_a_lone_surrogate() -> None:
    assert any("control characters" in e for e in password_profile_errors("\ud800abcdefg1"))


def test_profile_lists_every_problem_at_once() -> None:
    assert len(password_profile_errors("\x00")) == 4


def test_get_password_hasher_uses_the_configured_work_factor(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("JWT_SECRET", "s" * 32)
    monkeypatch.setenv("BCRYPT_ROUNDS", "10")
    get_security_settings.cache_clear()
    get_password_hasher.cache_clear()
    try:
        assert get_password_hasher().hash("correct-horse-1").startswith("$2b$10$")
    finally:
        get_security_settings.cache_clear()
        get_password_hasher.cache_clear()
