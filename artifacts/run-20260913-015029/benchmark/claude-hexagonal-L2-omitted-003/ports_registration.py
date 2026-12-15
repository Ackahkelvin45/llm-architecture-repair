"""Ports module.

Defines the abstract interfaces (ports) that the application core
depends on. Adapters implement these ports; the core never imports
concrete adapters directly.
"""

from abc import ABC, abstractmethod
from typing import Optional

from core_domain import User


class UserRepositoryPort(ABC):
    """Outbound port for persisting and retrieving users."""

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Return a user with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Outbound port for notifying users about registration events."""

    @abstractmethod
    def notify_registration(self, user: User) -> None:
        """Send a notification that the given user has registered."""
        raise NotImplementedError


class UserRegistrationPort(ABC):
    """Inbound port describing the use case exposed to driving adapters."""

    @abstractmethod
    def register_user(self, username: str, email: str) -> User:
        """Register a new user and return the created domain entity."""
        raise NotImplementedError