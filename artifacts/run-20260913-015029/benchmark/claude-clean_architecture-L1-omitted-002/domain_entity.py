"""Domain layer: core entities, value objects and domain exceptions.

This module has zero dependencies on other layers. It represents the
innermost circle of Clean Architecture.
"""

from dataclasses import dataclass, field
import re
import uuid


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain rules."""


class WeakPasswordError(DomainError):
    """Raised when a password does not satisfy domain strength rules."""


class DuplicateUserError(DomainError):
    """Raised when attempting to register a user that already exists."""


_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass(frozen=True)
class Email:
    """Value object representing a validated email address."""

    value: str

    def __post_init__(self):
        if not _EMAIL_PATTERN.match(self.value):
            raise InvalidEmailError(f"'{self.value}' is not a valid email address")

    def __str__(self):
        return self.value


@dataclass
class User:
    """Domain entity representing a registered user.

    A User is uniquely identified by its `user_id` and carries the
    minimal invariant data required by the business rules.
    """

    user_id: str
    email: Email
    password_hash: str
    is_active: bool = True

    @staticmethod
    def create(email: Email, password_hash: str) -> "User":
        """Factory method that builds a new User with a generated id."""
        return User(user_id=str(uuid.uuid4()), email=email, password_hash=password_hash)

    def deactivate(self):
        """Business behaviour: deactivate the user account."""
        self.is_active = False