"""Domain layer: core entities and value objects for user registration."""

import re
import uuid


class DomainError(Exception):
    """Raised when a domain invariant is violated."""


class Email:
    """Value object representing a validated e-mail address."""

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
    """Core domain entity representing a registered user."""

    def __init__(self, username: str, email: Email, password_hash: str, user_id: str = None):
        if not username or len(username) < 3:
            raise DomainError("Username must be at least 3 characters long")
        self.id = user_id or str(uuid.uuid4())
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(id={self.id}, username={self.username!r}, email={self.email.value!r})"