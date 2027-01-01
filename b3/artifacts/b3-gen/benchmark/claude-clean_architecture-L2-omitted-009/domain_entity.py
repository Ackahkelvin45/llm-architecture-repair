"""Domain layer: core business entities and value objects.

This module has no dependencies on any other layer. It defines the
fundamental business rules and data structures for user registration.
"""

import re


class DomainError(Exception):
    """Base exception for all domain rule violations."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain rules."""


class WeakPasswordError(DomainError):
    """Raised when a password does not meet the minimum security policy."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, address):
        if not isinstance(address, str) or not self._PATTERN.match(address):
            raise InvalidEmailError(f"Invalid email address: {address!r}")
        self._address = address.lower()

    @property
    def value(self):
        """Return the normalized email string."""
        return self._address

    def __eq__(self, other):
        return isinstance(other, Email) and self._address == other._address

    def __hash__(self):
        return hash(self._address)

    def __str__(self):
        return self._address


class Password:
    """Value object enforcing a minimal password strength policy."""

    MIN_LENGTH = 8

    def __init__(self, raw_password):
        if not isinstance(raw_password, str) or len(raw_password) < self.MIN_LENGTH:
            raise WeakPasswordError(
                f"Password must be at least {self.MIN_LENGTH} characters long."
            )
        if raw_password.isalpha() or raw_password.isdigit():
            raise WeakPasswordError(
                "Password must mix letters and digits."
            )
        self._raw_password = raw_password

    def hashed(self):
        """Return a simple (non-cryptographic) hash suitable for demo storage."""
        return f"hashed::{hash(self._raw_password)}"


class User:
    """Represents a registered user within the system."""

    def __init__(self, user_id, email: Email, password: Password, is_active=True):
        self.user_id = user_id
        self.email = email
        self.password_hash = password.hashed()
        self.is_active = is_active

    def deactivate(self):
        """Mark the user account as inactive."""
        self.is_active = False

    def __repr__(self):
        return f"User(id={self.user_id}, email={self.email})"