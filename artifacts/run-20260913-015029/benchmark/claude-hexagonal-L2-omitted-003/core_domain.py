"""Core domain module.

Contains the domain entities and value objects for the user
registration feature. This is the innermost layer of the hexagon and
has no dependencies on any other layer.
"""

import re
import uuid


class DomainError(Exception):
    """Base exception for domain rule violations."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not look valid."""


class DuplicateUserError(DomainError):
    """Raised when attempting to register a user that already exists."""


class User:
    """Represents a registered user.

    This is a plain domain entity: it knows nothing about databases,
    frameworks or delivery mechanisms.
    """

    _EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, username: str, email: str, user_id: str = None):
        if not username or not username.strip():
            raise DomainError("username must not be empty")
        if not self._EMAIL_RE.match(email or ""):
            raise InvalidEmailError(f"invalid email address: {email!r}")

        self.id = user_id or str(uuid.uuid4())
        self.username = username.strip()
        self.email = email.strip().lower()

    def __repr__(self) -> str:
        return f"User(id={self.id!r}, username={self.username!r}, email={self.email!r})"

    def __eq__(self, other) -> bool:
        return isinstance(other, User) and self.id == other.id