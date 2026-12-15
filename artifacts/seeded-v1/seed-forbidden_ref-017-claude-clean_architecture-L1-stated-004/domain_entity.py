"""Domain layer: core business entities and value objects.

This module has no dependencies on any other layer. It defines the
fundamental concepts of the "user registration" feature.
"""

import re
from datetime import datetime


class DomainError(Exception):
    """Base exception for all domain rule violations."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain rules."""


class WeakPasswordError(DomainError):
    """Raised when a password does not meet the domain's strength policy."""


_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Email:
    """Value object representing a validated email address.

    Encapsulates the invariant that an email must have a valid shape.
    """

    def __init__(self, address: str):
        if not address or not _EMAIL_PATTERN.match(address):
            raise InvalidEmailError(f"'{address}' is not a valid email address")
        self._address = address.lower().strip()

    @property
    def address(self) -> str:
        return self._address

    def __eq__(self, other):
        return isinstance(other, Email) and self._address == other._address

    def __hash__(self):
        return hash(self._address)

    def __str__(self):
        return self._address


class Password:
    """Value object enforcing the domain's password strength policy."""

    MIN_LENGTH = 8

    def __init__(self, raw_value: str):
        if not raw_value or len(raw_value) < self.MIN_LENGTH:
            raise WeakPasswordError(
                f"Password must be at least {self.MIN_LENGTH} characters long"
            )
        if not any(c.isdigit() for c in raw_value):
            raise WeakPasswordError("Password must contain at least one digit")
        self._raw_value = raw_value

    def matches(self, candidate: str) -> bool:
        """Compare a plain-text candidate against the stored password."""
        return self._raw_value == candidate


class User:
    """Domain entity representing a registered user.

    A ``User`` is uniquely identified by its email address and carries
    the registration timestamp along with the (already validated)
    password value object.
    """

    def __init__(self, email: Email, password: Password, registered_at: datetime = None):
        self.email = email
        self.password = password
        self.registered_at = registered_at or datetime.utcnow()

    def __repr__(self):
        return f"User(email={self.email}, registered_at={self.registered_at.isoformat()})"