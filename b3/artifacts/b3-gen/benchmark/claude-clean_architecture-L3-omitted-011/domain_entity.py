"""Domain layer: core business entities, value objects and domain exceptions.

This module has no dependencies on any other layer. It defines the
ubiquitous language of the "user registration" feature.
"""

import re
import uuid


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain rules."""


class WeakPasswordError(DomainError):
    """Raised when a password does not meet minimal security rules."""


class DuplicateUserError(DomainError):
    """Raised when a user with the same email already exists."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, raw_value: str):
        if not raw_value or not self._PATTERN.match(raw_value):
            raise InvalidEmailError(f"'{raw_value}' is not a valid email address")
        self._value = raw_value.lower().strip()

    @property
    def value(self) -> str:
        """Return the normalized string representation of the email."""
        return self._value

    def __eq__(self, other):
        return isinstance(other, Email) and self._value == other._value

    def __hash__(self):
        return hash(self._value)

    def __repr__(self):
        return f"Email({self._value!r})"


class Password:
    """Value object enforcing minimal password strength rules."""

    MIN_LENGTH = 8

    def __init__(self, raw_value: str):
        if not raw_value or len(raw_value) < self.MIN_LENGTH:
            raise WeakPasswordError(
                f"Password must be at least {self.MIN_LENGTH} characters long"
            )
        self._value = raw_value

    @property
    def value(self) -> str:
        """Return the raw password value (hashing is an infra concern)."""
        return self._value


class User:
    """Domain entity representing a registered user of the system."""

    def __init__(self, user_id: str, username: str, email: Email, password_hash: str):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @classmethod
    def create_new(cls, username: str, email: Email, password_hash: str) -> "User":
        """Factory method that creates a brand-new user with a fresh identity."""
        return cls(
            user_id=str(uuid.uuid4()),
            username=username,
            email=email,
            password_hash=password_hash,
        )

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username}, email={self.email.value})"