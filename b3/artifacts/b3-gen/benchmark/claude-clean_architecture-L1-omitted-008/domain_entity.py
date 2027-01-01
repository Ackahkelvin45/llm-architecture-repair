"""Domain layer: core entities, value objects and domain-specific errors.

This module has no dependencies on any other layer. It defines the
fundamental business objects and rules that are true regardless of how
the application is delivered (web, CLI, etc.) or how data is stored.
"""

import re
import uuid


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidUserDataError(DomainError):
    """Raised when user-provided data violates domain invariants."""


class UserAlreadyExistsError(DomainError):
    """Raised when attempting to create a user that already exists."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, address: str):
        if not address or not self._PATTERN.match(address):
            raise InvalidUserDataError(f"Invalid email address: {address!r}")
        self._address = address.lower()

    @property
    def value(self) -> str:
        """Return the normalized email string."""
        return self._address

    def __eq__(self, other):
        return isinstance(other, Email) and self._address == other._address

    def __repr__(self):
        return f"Email({self._address!r})"


class User:
    """Domain entity representing a registered user of the system."""

    def __init__(self, user_id: str, username: str, email: Email, password_hash: str):
        if not username or len(username) < 3:
            raise InvalidUserDataError("Username must be at least 3 characters long")
        if not password_hash:
            raise InvalidUserDataError("Password hash cannot be empty")

        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.is_active = True

    @classmethod
    def create_new(cls, username: str, email_address: str, password_hash: str) -> "User":
        """Factory method to create a brand-new User with a generated id."""
        user_id = str(uuid.uuid4())
        email = Email(email_address)
        return cls(user_id, username, email, password_hash)

    def deactivate(self) -> None:
        """Mark the user as inactive (business rule lives on the entity)."""
        self.is_active = False

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email.value!r})"