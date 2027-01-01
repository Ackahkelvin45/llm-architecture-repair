"""Domain layer: core business entities and value objects.

This module has no dependencies on any other layer. It defines the
fundamental concepts of the "user registration" feature.
"""

import re


class DomainError(Exception):
    """Base exception for rule violations inside the domain layer."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain rules."""


class WeakPasswordError(DomainError):
    """Raised when a password does not satisfy the domain's strength rule."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, address: str):
        if not address or not self._PATTERN.match(address):
            raise InvalidEmailError(f"'{address}' is not a valid email address")
        self._address = address.lower()

    @property
    def address(self) -> str:
        """Return the normalized email address string."""
        return self._address

    def __eq__(self, other):
        return isinstance(other, Email) and self._address == other._address

    def __hash__(self):
        return hash(self._address)

    def __str__(self):
        return self._address


class Password:
    """Value object enforcing a minimal password strength rule."""

    MIN_LENGTH = 8

    def __init__(self, raw_value: str):
        if not raw_value or len(raw_value) < self.MIN_LENGTH:
            raise WeakPasswordError(
                f"Password must be at least {self.MIN_LENGTH} characters long"
            )
        self._raw_value = raw_value

    @property
    def raw_value(self) -> str:
        """Return the raw (unhashed) password value."""
        return self._raw_value


class User:
    """Domain entity representing a registered user of the system."""

    def __init__(self, user_id: str, email: Email, password_hash: str):
        self.user_id = user_id
        self.email = email
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(id={self.user_id!r}, email={self.email.address!r})"