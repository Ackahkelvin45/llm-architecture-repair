"""Application ports (interfaces) the infrastructure layer must implement."""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User


class UserRepository(ABC):
    """Port describing persistence operations required by the application."""

    @abstractmethod
    def find_by_username(self, username: str) -> Optional[User]:
        """Return the user with the given username, or None."""

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user with the given email, or None."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""


class PasswordHasher(ABC):
    """Port describing password hashing required by the application."""

    @abstractmethod
    def hash(self, password: str) -> str:
        """Return a secure hash of the given plaintext password."""