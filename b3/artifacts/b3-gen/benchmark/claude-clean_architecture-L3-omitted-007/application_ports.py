"""Application layer: ports (abstract boundaries) used by use cases.

These abstract classes are implemented by the infrastructure layer and
consumed by the application layer, following the Dependency Inversion
Principle central to Clean Architecture.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User, Email


class UserRepository(ABC):
    """Abstract persistence port for User entities."""

    @abstractmethod
    def find_by_email(self, email: Email) -> Optional[User]:
        """Return the user with the given email, or None if absent."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user entity."""
        raise NotImplementedError


class PasswordHasher(ABC):
    """Abstract port for hashing and verifying passwords."""

    @abstractmethod
    def hash(self, raw_password: str) -> str:
        """Return a hashed representation of the raw password."""
        raise NotImplementedError

    @abstractmethod
    def verify(self, raw_password: str, hashed_password: str) -> bool:
        """Return True if raw_password matches hashed_password."""
        raise NotImplementedError


class IdGenerator(ABC):
    """Abstract port for generating unique identifiers."""

    @abstractmethod
    def new_id(self) -> str:
        """Return a newly generated unique identifier string."""
        raise NotImplementedError