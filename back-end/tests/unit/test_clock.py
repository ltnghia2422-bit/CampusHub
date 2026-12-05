from datetime import UTC, datetime, timedelta

import pytest

from app.core.clock import APP_TIMEZONE, FixedClock, SystemClock


def test_system_clock_returns_aware_server_time_in_ho_chi_minh() -> None:
    before = datetime.now(UTC)
    now = SystemClock().now()
    after = datetime.now(UTC)

    assert now.tzinfo == APP_TIMEZONE
    assert now.utcoffset() == timedelta(hours=7)
    assert before <= now <= after


def test_fixed_clock_converts_to_app_timezone() -> None:
    clock = FixedClock(datetime(2026, 1, 1, 20, 0, tzinfo=UTC))

    assert clock.now().isoformat() == "2026-01-02T03:00:00+07:00"


def test_fixed_clock_can_be_advanced() -> None:
    start = datetime(2026, 1, 1, tzinfo=UTC)
    clock = FixedClock(start)

    clock.advance(timedelta(hours=72))

    assert clock.now() == start + timedelta(hours=72)


def test_fixed_clock_rejects_naive_datetime() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        FixedClock(datetime(2026, 1, 1))  # noqa: DTZ001
