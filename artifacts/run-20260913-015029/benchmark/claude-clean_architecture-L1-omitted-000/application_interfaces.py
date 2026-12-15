"""Application layer: abstract ports (interfaces) required by use cases.

These interfaces define contracts that outer layers (infrastructure) must
implement. The application layer depends only on these abstractions, never
on concrete infrastructure classes, keeping the dependency arrow pointing
inward.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """Abstract repository port for persisting and retrieving User entities."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a user entity."""
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Return a user matching the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def next_id(self) -> str:
        """Generate a new unique identifier for a user."""
        raise NotImplementedError


class PasswordHasher(ABC):
    """Abstract port for hashing and verifying passwords."""

    @abstractmethod
    def hash(self, raw_password: str) -> str:
        """Return a hashed representation of the raw password."""
        raise NotImplementedError

    @abstractmethod
    def verify(self, raw_password: str, password_hash: str) -> bool:
        """Return True if raw_password matches password_hash."""
        raise NotImplementedError