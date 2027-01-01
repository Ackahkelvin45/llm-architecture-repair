"""Domain layer: core business entities and value objects.

This module has no dependencies on any other layer. It defines the
ubiquitous language of the "user registration" feature.
"""

import re


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain rules."""


class DuplicateEmailError(DomainError):
    """Raised when attempting to register a user with an existing email."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, raw_value: str):
        if not isinstance(raw_value, str) or not self._PATTERN.match(raw_value):
            raise InvalidEmailError(f"'{raw_value}' is not a valid email address")
        self._value = raw_value.lower()

    @property
    def value(self) -> str:
        """Return the normalized string form of the email."""
        return self._value

    def __eq__(self, other):
        return isinstance(other, Email) and other._value == self._value

    def __hash__(self):
        return hash(self._value)

    def __repr__(self):
        return f"Email({self._value!r})"


class UserId:
    """Value object wrapping a numeric user identifier."""

    def __init__(self, value: int):
        if not isinstance(value, int) or value < 0:
            raise DomainError("UserId must be a non-negative integer")
        self._value = value

    @property
    def value(self) -> int:
        """Return the raw integer identifier."""
        return self._value

    def __eq__(self, other):
        return isinstance(other, UserId) and other._value == self._value

    def __hash__(self):
        return hash(self._value)

    def __repr__(self):
        return f"UserId({self._value})"


class User:
    """Domain entity representing a registered user.

    Holds the invariants of a user: an identity, an email and a
    securely hashed password. No persistence or framework concerns live
    here.
    """

    def __init__(self, user_id: UserId, email: Email, password_hash: str):
        self._id = user_id
        self._email = email
        self._password_hash = password_hash

    @property
    def id(self) -> UserId:
        """Return the user's identifier."""
        return self._id

    @property
    def email(self) -> Email:
        """Return the user's email value object."""
        return self._email

    @property
    def password_hash(self) -> str:
        """Return the stored password hash (never the plaintext)."""
        return self._password_hash

    def __repr__(self):
        return f"User(id={self._id!r}, email={self._email!r})"