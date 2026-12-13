"""Server time (PA3 §4.2 Clock; PA2 D03, BR-13). Client timestamps are never trusted."""

from datetime import datetime, timedelta
from typing import Protocol
from zoneinfo import ZoneInfo

APP_TIMEZONE = ZoneInfo("Asia/Ho_Chi_Minh")


class Clock(Protocol):
    def now(self) -> datetime:
        """Return the current instant, timezone-aware, in APP_TIMEZONE."""
        ...


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(APP_TIMEZONE)


class FixedClock:
    """Controllable clock for tests."""

    def __init__(self, instant: datetime) -> None:
        self.set(instant)

    def now(self) -> datetime:
        return self._instant

    def set(self, instant: datetime) -> None:
        if instant.tzinfo is None or instant.utcoffset() is None:
            raise ValueError("FixedClock needs a timezone-aware datetime")
        self._instant = instant.astimezone(APP_TIMEZONE)

    def advance(self, delta: timedelta) -> None:
        self._instant += delta


def get_clock() -> Clock:
    """FastAPI dependency; tests override it with a FixedClock."""
    return SystemClock()
