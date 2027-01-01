"""Domain layer: repository interface (port) for user persistence.

Defined in the domain so that application code can depend on an
abstraction rather than a concrete infrastructure implementation.
"""

from abc import ABC, abstractmethod
from domain_entity import User


class UserRepository(ABC):
    """Abstract contract for storing and retrieving User entities."""

    @abstractmethod
    def add(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def get_by_username(self, username: str) -> User:
        """Retrieve a user by username or raise LookupError if absent."""
        raise NotImplementedError

    @abstractmethod
    def exists(self, username: str) -> bool:
        """Return True if a user with the given username is stored."""
        raise NotImplementedError