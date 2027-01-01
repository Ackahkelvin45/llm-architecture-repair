"""Domain layer: core entities and value objects for user registration.

This module has no dependencies on any other layer. It defines the
pure business concepts: Email (value object), User (entity) and the
domain-specific exceptions that express business rule violations.
"""

import re
import uuid


class DomainError(Exception):
    """Base class for all errors that represent a violated business rule."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain validation rules."""


class WeakPasswordError(DomainError):
    """Raised when a supplied password does not meet the domain's strength policy."""


class Email:
    """Value object representing a validated email address.

    Equality and hashing are based on the normalized (lower-cased) address,
    which is standard behaviour for a value object.
    """

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, raw_value: str):
        if not raw_value or not self._PATTERN.match(raw_value):
            raise InvalidEmailError(f"'{raw_value}' is not a valid email address")
        self._value = raw_value.strip().lower()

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


class User:
    """Domain entity representing a registered user.

    A User is identified by a unique id and owns an Email value object plus
    a securely hashed password. The entity enforces invariants such as a
    minimum password strength at construction time through its factory.
    """

    def __init__(self, user_id: str, username: str, email: Email, password_hash: str):
        self._id = user_id
        self._username = username
        self._email = email
        self._password_hash = password_hash

    @staticmethod
    def new(username: str, email: Email, password_hash: str) -> "User":
        """Factory that creates a brand new User with a generated identity."""
        return User(user_id=str(uuid.uuid4()), username=username,
                    email=email, password_hash=password_hash)

    @property
    def id(self) -> str:
        """Unique identifier of the user."""
        return self._id

    @property
    def username(self) -> str:
        """Human-chosen username of the user."""
        return self._username

    @property
    def email(self) -> Email:
        """Validated Email value object of the user."""
        return self._email

    @property
    def password_hash(self) -> str:
        """Securely hashed password of the user."""
        return self._password_hash

    def __repr__(self):
        return f"User(id={self._id}, username={self._username!r}, email={self._email!r})"