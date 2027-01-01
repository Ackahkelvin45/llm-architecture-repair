"""Port definitions (abstract interfaces) for the registration feature.

These ports define the boundary between the application core and the
outside world. They must not depend on core or adapter modules so that
either side can be swapped independently.
"""

from abc import ABC, abstractmethod


class UserRepositoryPort(ABC):
    """Secondary port describing persistence operations for users."""

    @abstractmethod
    def find_by_username(self, username: str):
        """Return a stored user matching username, or None."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user):
        """Persist the given user object."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Secondary port describing notification delivery."""

    @abstractmethod
    def send_welcome_message(self, email: str, username: str):
        """Send a welcome notification to the given email."""
        raise NotImplementedError