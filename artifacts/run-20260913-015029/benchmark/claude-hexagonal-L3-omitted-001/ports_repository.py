"""Port definitions for persistence operations.

Ports are abstract boundaries defined by the core/application layer.
Adapters must implement these interfaces to be plugged into the
hexagon. This module defines the outbound (driven) persistence port.
"""

from abc import ABC, abstractmethod
from core_entities import User


class UserRepositoryPort(ABC):
    """Abstract port describing how the application persists and
    retrieves User entities, independent of any concrete storage
    technology.
    """

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def find_by_username(self, username: str) -> User:
        """Return a user by username or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str) -> User:
        """Return a user by email or None if not found."""
        raise NotImplementedError