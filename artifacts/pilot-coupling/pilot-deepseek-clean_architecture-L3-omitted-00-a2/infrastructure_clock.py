"""Infrastructure layer: time source implementations."""

from datetime import datetime, timezone


class Clock:
    """Provides the current time to the application layer."""

    def now(self) -> datetime:
        """Return the current UTC time."""
        return datetime.now(timezone.utc)


class FixedClock(Clock):
    """A clock that returns a fixed time, useful for tests."""

    def __init__(self, fixed: datetime) -> None:
        self._fixed = fixed

    def now(self) -> datetime:
        """Return the configured fixed time."""
        return self._fixed