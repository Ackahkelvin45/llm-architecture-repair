"""Port module defining the persistence contract required by the core."""
from abc import ABC, abstractmethod


class UserRepositoryPort(ABC):
    """Abstract port describing persistence operations for User entities."""

    @abstractmethod
    def add(self, user):
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def exists_by_email(self, email: str) -> bool:
        """Return True if a user with the given email already exists."""
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, user_id: str):
        """Retrieve a user by its identifier, or None if not found."""
        raise NotImplementedError