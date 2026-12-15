"""Application-layer ports (interfaces) for persistence.

This module defines the abstract gateway the application layer depends on.
The domain layer does not import this file. Implementations live in the
infrastructure layer, which satisfies the Dependency Inversion Principle.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """Abstract port describing how users are stored and retrieved.

    The application service depends only on this interface, never on a
    concrete database implementation.
    """

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user with the given email, or None if absent."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> User:
        """Persist the given user and return the stored representation."""
        raise NotImplementedError

    @abstractmethod
    def next_id(self) -> int:
        """Return the next available unique user id."""
        raise NotImplementedError