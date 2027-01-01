"""Domain layer: repository abstraction (port) for user persistence."""

from abc import ABC, abstractmethod
from domain_entity import User


class UserRepository(ABC):
    """Abstract contract for storing and retrieving User entities.

    This interface belongs to the domain layer; concrete implementations
    live in the infrastructure layer and are injected at runtime.
    """

    @abstractmethod
    def add(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def exists_by_username(self, username: str) -> bool:
        """Return True if a user with the given username already exists."""
        raise NotImplementedError

    @abstractmethod
    def exists_by_email(self, email: str) -> bool:
        """Return True if a user with the given email already exists."""
        raise NotImplementedError

    @abstractmethod
    def get_by_username(self, username: str) -> User:
        """Return the user matching the given username, or None."""
        raise NotImplementedError