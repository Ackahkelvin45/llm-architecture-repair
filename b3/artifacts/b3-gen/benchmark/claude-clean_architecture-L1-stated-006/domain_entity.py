"""Domain layer: core entities and value objects for user registration.

This module has zero dependencies on any other layer, as required by
Clean Architecture's dependency rule.
"""

import re


class InvalidEmailError(Exception):
    """Raised when an email address fails domain-level validation."""


class InvalidUsernameError(Exception):
    """Raised when a username fails domain-level validation."""


class DuplicateUserError(Exception):
    """Raised when attempting to register a user that already exists."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, raw_value: str):
        if not raw_value or not self._PATTERN.match(raw_value):
            raise InvalidEmailError(f"'{raw_value}' is not a valid email address")
        self._value = raw_value.lower()

    @property
    def value(self) -> str:
        """Return the normalized email string."""
        return self._value

    def __eq__(self, other):
        return isinstance(other, Email) and self._value == other._value

    def __repr__(self):
        return f"Email({self._value!r})"


class Username:
    """Value object representing a validated username."""

    _MIN_LEN = 3
    _MAX_LEN = 32

    def __init__(self, raw_value: str):
        if not raw_value or not (self._MIN_LEN <= len(raw_value) <= self._MAX_LEN):
            raise InvalidUsernameError(
                f"Username must be between {self._MIN_LEN} and {self._MAX_LEN} chars"
            )
        if not re.match(r"^[A-Za-z0-9_]+$", raw_value):
            raise InvalidUsernameError("Username may only contain letters, digits, underscore")
        self._value = raw_value

    @property
    def value(self) -> str:
        """Return the raw username string."""
        return self._value

    def __eq__(self, other):
        return isinstance(other, Username) and self._value == other._value

    def __repr__(self):
        return f"Username({self._value!r})"


class User:
    """Domain entity representing a registered user."""

    def __init__(self, user_id: int, username: Username, email: Email, password_hash: str):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def describe(self) -> str:
        """Return a human-readable description of this user."""
        return f"User(id={self.user_id}, username={self.username.value}, email={self.email.value})"