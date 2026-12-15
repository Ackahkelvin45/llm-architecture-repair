"""Ports module.

Defines the abstract boundaries (interfaces) that the core application
depends upon. Ports never import core or adapters; they are pure contracts
that both sides agree to honor.
"""

from abc import ABC, abstractmethod
import core_domain


class UserRepositoryPort(ABC):
    """Abstract port describing persistence operations for User entities.

    Any adapter that wants to provide storage capabilities for users must
    implement this interface.
    """

    @abstractmethod
    def save(self, user) -> None:
        """Persists a user instance."""
        raise NotImplementedError

    @abstractmethod
    def find_by_username(self, username: str):
        """Returns a user by username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def exists_by_email(self, email: str) -> bool:
        """Returns True if a user with the given email already exists."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Abstract port describing outbound notification capabilities."""

    @abstractmethod
    def notify_registration(self, user) -> None:
        """Notifies external systems/users about a successful registration."""
        raise NotImplementedError


_SEED_REF = core_domain.DomainError
