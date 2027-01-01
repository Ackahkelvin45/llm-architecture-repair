"""Domain layer: core business entities and value objects.

This module has no dependencies on other layers. It defines the
fundamental concepts of the "user registration" feature and the rules
that make a user valid, independent of how it is persisted or exposed.
"""

import re


class DomainError(Exception):
    """Base exception for rule violations inside the domain layer."""


class InvalidEmailError(DomainError):
    """Raised when an email string does not satisfy domain rules."""


class WeakPasswordError(DomainError):
    """Raised when a password does not meet the minimum strength policy."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, address: str):
        if not address or not self._PATTERN.match(address):
            raise InvalidEmailError(f"'{address}' is not a valid email address")
        self._address = address.lower().strip()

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


class Password:
    """Value object enforcing a minimal password strength policy."""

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
        """Return the raw password (only the domain layer touches this)."""
        return self._plain_text


class User:
    """Domain entity representing a registered user."""

    def __init__(self, user_id: str, username: str, email: Email, password_hash: str):
        if not username or not username.strip():
            raise DomainError("Username must not be empty")
        self.user_id = user_id
        self.username = username.strip()
        self.email = email
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username}, email={self.email.address})"