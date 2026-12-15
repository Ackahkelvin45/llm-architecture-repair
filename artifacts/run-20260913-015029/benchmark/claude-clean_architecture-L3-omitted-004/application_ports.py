"""Application layer: abstract ports (interfaces) used by the use cases.

These are pure abstractions; concrete implementations live in the
infrastructure layer and are injected at runtime, keeping the application
layer independent of any specific storage or delivery mechanism.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepositoryPort(ABC):
    """Abstract repository contract for persisting and retrieving users."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Retrieve a user by email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, user_id: str) -> Optional[User]:
        """Retrieve a user by id, or None if not found."""
        raise NotImplementedError


class PasswordHasherPort(ABC):
    """Abstract contract for hashing and verifying passwords."""

    @abstractmethod
    def hash(self, raw_password: str) -> str:
        """Return a hashed representation of the raw password."""
        raise NotImplementedError

    @abstractmethod
    def verify(self, raw_password: str, password_hash: str) -> bool:
        """Return True if raw_password matches the given hash."""
        raise NotImplementedError


class IdGeneratorPort(ABC):
    """Abstract contract for generating unique identifiers."""

    @abstractmethod
    def new_id(self) -> str:
        """Return a new unique identifier."""
        raise NotImplementedError