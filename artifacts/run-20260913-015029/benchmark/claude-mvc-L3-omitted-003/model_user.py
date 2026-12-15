"""Domain-level model module.

Defines the core `User` entity and an in-memory repository used to
persist users. This module has no knowledge of controllers or views;
it purely represents data and data-access concerns.
"""

import hashlib
import re
from typing import Dict, Optional


class UserValidationError(Exception):
    """Raised when user input data fails validation rules."""


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that already exists."""


class User:
    """Represents a registered user.

    Stores the username, email and a hashed password. Passwords are
    never stored in plain text.
    """

    _EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, username: str, email: str, password_hash: str):
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @classmethod
    def validate_email(cls, email: str) -> bool:
        """Return True if `email` looks like a valid email address."""
        return bool(cls._EMAIL_RE.match(email))

    @staticmethod
    def hash_password(raw_password: str) -> str:
        """Return a SHA-256 hash of the given raw password."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    def to_dict(self) -> dict:
        """Serialize the user (excluding sensitive data) to a dict."""
        return {"username": self.username, "email": self.email}

    def __repr__(self) -> str:
        return f"User(username={self.username!r}, email={self.email!r})"


class UserRepository:
    """In-memory storage for `User` instances.

    Acts as the persistence layer for the model. A real implementation
    would talk to a database instead of a dict.
    """

    def __init__(self):
        self._users: Dict[str, User] = {}

    def exists(self, username: str) -> bool:
        """Check whether a user with the given username exists."""
        return username in self._users

    def add(self, user: User) -> None:
        """Add a new user to the repository.

        Raises:
            UserAlreadyExistsError: if the username is already taken.
        """
        if self.exists(user.username):
            raise UserAlreadyExistsError(
                f"Username '{user.username}' is already registered."
            )
        self._users[user.username] = user

    def get(self, username: str) -> Optional[User]:
        """Retrieve a user by username, or None if not found."""
        return self._users.get(username)

    def count(self) -> int:
        """Return the number of registered users."""
        return len(self._users)