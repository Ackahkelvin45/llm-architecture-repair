"""Ports layer: abstract interfaces that the core depends on.

These define the boundary between the application core and the
outside world (driven ports). Adapters must implement these.
"""

from abc import ABC, abstractmethod
from typing import Optional

from core_domain import User


class UserRepositoryPort(ABC):
    """Outbound port for persisting and retrieving User entities."""

    @abstractmethod
    def find_by_username(self, username: str) -> Optional[User]:
        """Return a User by username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a User entity."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Outbound port for sending notifications to users."""

    @abstractmethod
    def notify_registration(self, user: User) -> None:
        """Notify the given user that registration succeeded."""
        raise NotImplementedError


class UserRegistrationPort(ABC):
    """Inbound port describing the use case exposed to driving adapters."""

    @abstractmethod
    def register_user(self, username: str, email: str) -> User:
        """Register a new user and return the created entity."""
        raise NotImplementedError