"""Ports module defining abstract interfaces (boundaries) for the core.

These ports decouple the application core from any concrete
infrastructure technology, allowing adapters to be swapped freely.
"""

from abc import ABC, abstractmethod
from core_domain import User


class UserRepositoryPort(ABC):
    """Abstract port describing persistence operations for User entities."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a user."""
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str) -> User:
        """Find a user by email address, returns None if not found."""
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, user_id: str) -> User:
        """Find a user by unique identifier, returns None if not found."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Abstract port describing outbound notification behaviour."""

    @abstractmethod
    def notify(self, user: User, message: str) -> None:
        """Send a notification message to the given user."""
        raise NotImplementedError