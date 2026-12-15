"""Domain layer: core business entities, value objects and domain exceptions.

This module has no dependencies on any other layer. It expresses the
fundamental business rules of the "user registration" feature.
"""

import re
import uuid


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain rules."""


class WeakPasswordError(DomainError):
    """Raised when a password does not meet the minimum security policy."""


class Email:
    """Value object representing a validated email address.

    Encapsulates the invariant that an email must match a basic pattern.
    """

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, address: str):
        if not address or not self._PATTERN.match(address):
            raise InvalidEmailError(f"'{address}' is not a valid email address")
        self._address = address.lower()

    @property
    def address(self) -> str:
        return self._address

    def __eq__(self, other):
        return isinstance(other, Email) and other._address == self._address

    def __repr__(self):
        return f"Email({self._address!r})"


class User:
    """Domain entity representing a registered user.

    Holds identity and the invariants required for a user to exist,
    independent of how it is persisted or presented.
    """

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, username: str, email: Email, password_hash: str, user_id: str = None):
        if not username or len(username.strip()) == 0:
            raise DomainError("Username must not be empty")
        self.id = user_id or str(uuid.uuid4())
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @staticmethod
    def validate_password_strength(raw_password: str) -> None:
        """Enforces the domain rule for password strength."""
        if raw_password is None or len(raw_password) < User.MIN_PASSWORD_LENGTH:
            raise WeakPasswordError(
                f"Password must be at least {User.MIN_PASSWORD_LENGTH} characters long"
            )

    def __repr__(self):
        return f"User(id={self.id}, username={self.username}, email={self.email})"