"""Ports module.

Defines the abstract boundaries (ports) that the application core
depends on. Concrete adapters must implement these interfaces. This
keeps the core decoupled from any specific technology.
"""

from abc import ABC, abstractmethod
from core_domain import User


class UserRepositoryPort(ABC):
    """Abstract port describing persistence operations for User entities."""

    @abstractmethod
    def find_by_username(self, username: str):
        """Return a User with the given username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Abstract port describing outbound notification capability."""

    @abstractmethod
    def send_welcome_message(self, user: User) -> None:
        """Notify the user that their registration succeeded."""
        raise NotImplementedError


class PasswordHasherPort(ABC):
    """Abstract port describing password hashing capability."""

    @abstractmethod
    def hash_password(self, plain_password: str) -> str:
        """Return a hashed representation of the given plaintext password."""
        raise NotImplementedError