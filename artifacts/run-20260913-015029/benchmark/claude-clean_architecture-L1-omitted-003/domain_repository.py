"""Domain layer: repository abstraction.

Defines the contract that any persistence mechanism must fulfil,
without knowing anything about databases, files, or frameworks.
"""
from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """Abstract repository describing persistence operations for User.

    Concrete implementations live in the infrastructure layer.
    """

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        """Return the User with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> User:
        """Persist the given user and return the stored instance."""
        raise NotImplementedError

    @abstractmethod
    def next_id(self) -> int:
        """Generate the next unique identifier for a new user."""
        raise NotImplementedError