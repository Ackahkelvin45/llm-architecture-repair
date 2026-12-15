"""Ports module: defines the abstract boundaries (interfaces) that the
core application needs from the outside world.

These are 'ports' in Hexagonal Architecture terminology. The core depends
only on these abstractions, never on concrete implementations.
"""

from abc import ABC, abstractmethod
from core_domain import User


class UserRepositoryPort(ABC):
    """Port describing persistence operations required for User entities."""

    @abstractmethod
    def find_by_username(self, username: str) -> User:
        """Return a User by username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new or updated User."""
        raise NotImplementedError

    @abstractmethod
    def list_all(self):
        """Return all stored users."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Port describing outbound notification capability."""

    @abstractmethod
    def notify_registration(self, user: User) -> None:
        """Notify some external channel that a user has registered."""
        raise NotImplementedError