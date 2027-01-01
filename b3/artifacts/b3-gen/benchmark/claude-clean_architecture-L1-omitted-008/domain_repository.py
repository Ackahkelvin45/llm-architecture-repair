"""Domain layer: repository interface (port).

Defines the abstract contract that any persistence mechanism must satisfy
in order to store and retrieve User entities. The domain and application
layers depend only on this abstraction, never on concrete infrastructure.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """Abstract repository port for User persistence operations."""

    @abstractmethod
    def add(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def get_by_username(self, username: str) -> Optional[User]:
        """Retrieve a user by username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def exists_by_username(self, username: str) -> bool:
        """Return True if a user with the given username already exists."""
        raise NotImplementedError