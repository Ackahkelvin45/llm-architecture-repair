"""Ports (interfaces) that the application core depends upon.

These are pure abstractions. Concrete implementations live in the
adapters layer and are injected at the composition root.
"""

from abc import ABC, abstractmethod
from typing import Optional

from core_models import Email, User


class UserRepositoryPort(ABC):
    """Outbound port describing persistence operations for users."""

    @abstractmethod
    def find_by_email(self, email: Email) -> Optional[User]:
        """Return the user with the given email, or None if absent."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> User:
        """Persist the user and return the stored instance with its id."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Outbound port for notifying users about account events."""

    @abstractmethod
    def send_welcome(self, user: User) -> None:
        """Send a welcome message to the newly registered user."""
        raise NotImplementedError