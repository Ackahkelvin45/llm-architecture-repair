"""Domain layer: core business entities, value objects and domain exceptions.

This module has zero dependencies on any other layer. It defines the
ubiquitous language of the user-registration feature.
"""

import re
import uuid


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidEmailError(DomainError):
    """Raised when an email value does not satisfy domain invariants."""


class InvalidUsernameError(DomainError):
    """Raised when a username does not satisfy domain invariants."""


class DuplicateUserError(DomainError):
    """Raised when attempting to register a user that already exists."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, raw_value: str):
        if not raw_value or not self._PATTERN.match(raw_value):
            raise InvalidEmailError(f"'{raw_value}' is not a valid email address")
        self._value = raw_value.strip().lower()

    @property
    def value(self) -> str:
        """Return the normalized string form of the email."""
        return self._value

    def __eq__(self, other):
        return isinstance(other, Email) and other._value == self._value

    def __repr__(self):
        return f"Email({self._value!r})"


class Username:
    """Value object representing a validated username."""

    def __init__(self, raw_value: str):
        if not raw_value or len(raw_value.strip()) < 3:
            raise InvalidUsernameError("username must be at least 3 characters long")
        self._value = raw_value.strip()

    @property
    def value(self) -> str:
        """Return the string form of the username."""
        return self._value

    def __repr__(self):
        return f"Username({self._value!r})"


class User:
    """The User entity: the central business object of this feature."""

    def __init__(self, user_id: str, username: Username, email: Email, password_hash: str):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @classmethod
    def create_new(cls, username: Username, email: Email, password_hash: str) -> "User":
        """Factory method that creates a brand-new User with a fresh identity."""
        return cls(user_id=str(uuid.uuid4()), username=username, email=email,
                   password_hash=password_hash)

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username.value}, email={self.email.value})"