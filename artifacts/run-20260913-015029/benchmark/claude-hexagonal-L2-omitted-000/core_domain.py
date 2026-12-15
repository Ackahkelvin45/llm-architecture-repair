"""Core domain module.

Contains the domain entities and domain-level exceptions for the
user registration feature. This module has no dependencies on any
other layer - it is the heart of the hexagon.
"""

import re
from datetime import datetime


class InvalidEmailError(Exception):
    """Raised when an email address does not pass domain validation."""


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a user that already exists."""


class User:
    """Represents a registered user of the system.

    This is a domain entity: it encapsulates identity and invariants
    related to a user, independent of any storage or delivery mechanism.
    """

    EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, username: str, email: str, password_hash: str):
        if not username or not username.strip():
            raise ValueError("Username must not be empty")
        if not self.EMAIL_REGEX.match(email):
            raise InvalidEmailError(f"Invalid email address: {email}")

        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.created_at = datetime.utcnow()

    def __repr__(self):
        return f"User(username={self.username!r}, email={self.email!r})"