"""Ports layer: abstract interfaces (boundaries) the application core depends on.

These are the "driven" ports in hexagonal architecture terms - the core
defines what it needs, and adapters provide concrete implementations.
"""

from abc import ABC, abstractmethod
from typing import Optional

from core_domain import User


class UserRepositoryPort(ABC):
    """Port describing persistence operations required for User entities."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a user."""
        raise NotImplementedError

    @abstractmethod
    def find_by_username(self, username: str) -> Optional[User]:
        """Retrieve a user by username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def exists(self, username: str) -> bool:
        """Return True if a user with the given username already exists."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Port describing outbound notification capabilities."""

    @abstractmethod
    def notify_registration(self, user: User) -> None:
        """Notify external systems/users that registration succeeded."""
        raise NotImplementedError