"""Domain layer: core entities and value objects for user registration.

This module has zero dependencies on other layers, as required by
Clean Architecture: domain must not import application, presentation,
or infrastructure code.
"""

import re
from datetime import datetime


class InvalidEmailError(ValueError):
    """Raised when an email address does not satisfy domain rules."""


class InvalidPasswordError(ValueError):
    """Raised when a password does not satisfy domain rules."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, value: str):
        """Create an Email, validating its format.

        Raises:
            InvalidEmailError: if the value is not a well formed email.
        """
        if not value or not self._PATTERN.match(value):
            raise InvalidEmailError(f"'{value}' is not a valid email address")
        self.value = value.lower()

    def __eq__(self, other):
        return isinstance(other, Email) and self.value == other.value

    def __hash__(self):
        return hash(self.value)

    def __str__(self):
        return self.value


class User:
    """Domain entity representing a registered user.

    Encapsulates the invariants a User must always satisfy.
    """

    def __init__(self, user_id: int, email: Email, password_hash: str,
                 created_at: datetime = None):
        if len(password_hash) < 8:
            raise InvalidPasswordError("Password hash too short to be valid")
        self.user_id = user_id
        self.email = email
        self.password_hash = password_hash
        self.created_at = created_at or datetime.utcnow()

    def matches_password_hash(self, candidate_hash: str) -> bool:
        """Check whether a candidate hash matches the stored one."""
        return self.password_hash == candidate_hash

    def __repr__(self):
        return f"User(id={self.user_id}, email={self.email})"