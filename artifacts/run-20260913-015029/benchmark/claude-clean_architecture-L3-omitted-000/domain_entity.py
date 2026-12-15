"""Domain layer: core business entities, value objects, domain errors,
and abstract ports (interfaces) that the application layer depends on.

This module has NO dependencies on any other layer. Everything here is
pure business logic and abstractions that inner rules of the system
are built around.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional
import re


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidRegistrationDataError(DomainError):
    """Raised when registration data violates domain invariants."""


class UserAlreadyExistsError(DomainError):
    """Raised when attempting to register a user that already exists."""


@dataclass(frozen=True)
class User:
    """Domain entity representing a registered user.

    A `User` is an immutable value once created; any change results in
    a new instance. Identity is carried by `user_id`.
    """

    user_id: str
    username: str
    email: str
    password_hash: str

    def __post_init__(self) -> None:
        if not self.username or len(self.username) < 3:
            raise InvalidRegistrationDataError(
                "Username must be at least 3 characters long."
            )
        if not self._is_valid_email(self.email):
            raise InvalidRegistrationDataError(f"Invalid email address: {self.email}")

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        return bool(re.match(pattern, email))


class UserRepository(ABC):
    """Abstract port describing persistence operations for `User`.

    Concrete implementations live in the infrastructure layer. The
    domain/application layers only know about this abstraction.
    """

    @abstractmethod
    def find_by_username(self, username: str) -> Optional[User]:
        """Return a user with the given username, or None."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new (or updated) user."""
        raise NotImplementedError

    @abstractmethod
    def next_identity(self) -> str:
        """Generate a new unique identifier for a user."""
        raise NotImplementedError


class PasswordHasher(ABC):
    """Abstract port describing password hashing behaviour."""

    @abstractmethod
    def hash(self, raw_password: str) -> str:
        """Return a hashed representation of `raw_password`."""
        raise NotImplementedError