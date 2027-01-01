"""Domain layer: repository abstraction for persisting User entities.

This module defines only the contract (an abstract base class) that any
persistence mechanism must satisfy. It depends solely on domain_entity,
keeping the domain layer free of application/infrastructure/presentation
concerns.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """Abstract repository describing persistence operations for User entities.

    Concrete implementations live in the infrastructure layer; the domain
    and application layers only ever depend on this interface.
    """

    @abstractmethod
    def add(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def get_by_username(self, username: str) -> Optional[User]:
        """Return the user with the given username, or None if absent."""
        raise NotImplementedError

    @abstractmethod
    def exists_with_email(self, email_value: str) -> bool:
        """Return True if a user with the given normalized email already exists."""
        raise NotImplementedError