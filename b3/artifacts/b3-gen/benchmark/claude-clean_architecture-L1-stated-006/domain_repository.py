"""Domain layer: repository interface (port) for user persistence.

Defined in the domain so that the application layer can depend on an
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
    def exists_with_username(self, username: str) -> bool:
        """Return True if a user with the given username already exists."""
        raise NotImplementedError

    @abstractmethod
    def exists_with_email(self, email: str) -> bool:
        """Return True if a user with the given email already exists."""
        raise NotImplementedError

    @abstractmethod
    def next_id(self) -> int:
        """Generate the next available user id."""
        raise NotImplementedError