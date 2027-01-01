"""Domain layer: core business entities, value objects and domain exceptions.

This module has no dependencies on any other layer. It defines the
ubiquitous language of the user-registration feature.
"""

import re
import uuid


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain rules."""


class DuplicateUserError(DomainError):
    """Raised when attempting to register a user that already exists."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, address: str):
        if not address or not self._PATTERN.match(address):
            raise InvalidEmailError(f"Invalid email address: {address!r}")
        self._address = address.lower()

    @property
    def address(self) -> str:
        """Return the normalized email string."""
        return self._address

    def __eq__(self, other):
        return isinstance(other, Email) and self._address == other._address

    def __hash__(self):
        return hash(self._address)

    def __repr__(self):
        return f"Email({self._address!r})"


class User:
    """Core domain entity representing a registered user."""

    def __init__(self, user_id: str, username: str, email: Email, password_hash: str):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @staticmethod
    def create(username: str, email: Email, password_hash: str) -> "User":
        """Factory method that creates a new User with a fresh identity."""
        return User(user_id=str(uuid.uuid4()), username=username,
                    email=email, password_hash=password_hash)

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username}, email={self.email})"