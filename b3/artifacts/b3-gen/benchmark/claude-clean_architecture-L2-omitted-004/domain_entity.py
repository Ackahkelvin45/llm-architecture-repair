"""Domain layer: core business entities, value objects and domain exceptions.

This module has zero knowledge of application use cases, frameworks, or
persistence technology. It only expresses the core business rules.
"""

import re
import uuid


class DomainError(Exception):
    """Base class for all domain-level rule violations."""


class InvalidEmailError(DomainError):
    """Raised when an email value does not satisfy domain format rules."""


class WeakPasswordError(DomainError):
    """Raised when a password does not meet the domain's strength policy."""


class DuplicateUserError(DomainError):
    """Raised when attempting to register a user that already exists."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, value: str):
        if not value or not self._PATTERN.match(value):
            raise InvalidEmailError(f"'{value}' is not a valid email address")
        self._value = value.lower().strip()

    @property
    def value(self) -> str:
        """Return the normalized email string."""
        return self._value

    def __eq__(self, other):
        return isinstance(other, Email) and self._value == other._value

    def __hash__(self):
        return hash(self._value)

    def __str__(self):
        return self._value


class Password:
    """Value object that enforces a minimal password strength policy."""

    MIN_LENGTH = 8

    def __init__(self, plain_text: str):
        if not plain_text or len(plain_text) < self.MIN_LENGTH:
            raise WeakPasswordError(
                f"Password must be at least {self.MIN_LENGTH} characters long"
            )
        if plain_text.isalpha() or plain_text.isdigit():
            raise WeakPasswordError(
                "Password must mix letters and digits"
            )
        self._plain_text = plain_text

    @property
    def plain_text(self) -> str:
        """Return the raw password text (only used transiently during hashing)."""
        return self._plain_text


class User:
    """The User entity: the central business object of this feature."""

    def __init__(self, user_id: str, username: str, email: Email, password_hash: str):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @staticmethod
    def new(username: str, email: Email, password_hash: str) -> "User":
        """Factory method that creates a brand-new User with a fresh identity."""
        return User(user_id=str(uuid.uuid4()), username=username,
                     email=email, password_hash=password_hash)

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username}, email={self.email})"