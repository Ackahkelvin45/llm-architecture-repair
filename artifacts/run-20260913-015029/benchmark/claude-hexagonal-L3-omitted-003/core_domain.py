"""Domain layer: core entities and value objects for the user registration feature."""

import re
import uuid


class DomainError(Exception):
    """Raised when a domain invariant is violated."""


class User:
    """Represents a registered user in the system.

    This is a pure domain entity: it has no knowledge of databases,
    frameworks or delivery mechanisms.
    """

    EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, username: str, email: str, password_hash: str, user_id: str = None):
        if not username or len(username) < 3:
            raise DomainError("Username must be at least 3 characters long.")
        if not self.EMAIL_PATTERN.match(email or ""):
            raise DomainError(f"Invalid email address: {email!r}")
        if not password_hash:
            raise DomainError("Password hash cannot be empty.")

        self.user_id = user_id or str(uuid.uuid4())
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email!r})"