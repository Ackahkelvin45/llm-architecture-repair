"""Domain layer: abstract ports (interfaces) implemented by outer layers."""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """Port describing persistence operations for User entities.

    Concrete implementations live in the infrastructure layer and may
    be backed by any storage technology.
    """

    @abstractmethod
    def exists_by_email(self, email: str) -> bool:
        """Return True if a user with the given email already exists."""
        raise NotImplementedError

    @abstractmethod
    def add(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        """Retrieve a user by email, or None if not found."""
        raise NotImplementedError


class PasswordHasher(ABC):
    """Port describing password hashing behaviour."""

    @abstractmethod
    def hash(self, plain_text_password: str) -> str:
        """Return a hashed representation of the given password."""
        raise NotImplementedError