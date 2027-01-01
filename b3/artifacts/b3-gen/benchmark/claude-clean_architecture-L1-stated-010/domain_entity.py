"""Domain layer: core entities and value objects for user registration.

This module has zero knowledge of application, infrastructure or
presentation layers. It only expresses business concepts and invariants.
"""

import re


class DomainError(Exception):
    """Raised when a domain invariant is violated."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, address: str):
        if not address or not self._PATTERN.match(address):
            raise DomainError(f"Invalid email address: {address!r}")
        self._address = address.lower()

    @property
    def value(self) -> str:
        """Return the normalized email string."""
        return self._address

    def __eq__(self, other):
        return isinstance(other, Email) and other.value == self.value

    def __repr__(self):
        return f"Email({self._address!r})"


class User:
    """Domain entity representing a registered user.

    Encapsulates the invariants a user must satisfy: non-empty username,
    valid email and a non-empty password hash.
    """

    def __init__(self, user_id: str, username: str, email: Email, password_hash: str):
        if not username or not username.strip():
            raise DomainError("Username must not be empty")
        if not password_hash:
            raise DomainError("Password hash must not be empty")
        self.user_id = user_id
        self.username = username.strip()
        self.email = email
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(id={self.user_id!r}, username={self.username!r}, email={self.email.value!r})"