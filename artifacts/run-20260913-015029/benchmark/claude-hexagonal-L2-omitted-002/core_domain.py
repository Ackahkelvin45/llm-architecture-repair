"""Core domain module: contains the pure business entities.

This module has no dependencies on any other layer. It represents the
innermost hexagon in the Hexagonal Architecture.
"""

import uuid


class User:
    """Domain entity representing a registered user.

    Encapsulates the invariants and identity of a user in the system.
    """

    def __init__(self, username: str, email: str, user_id: str = None):
        if not username or not email:
            raise ValueError("username and email are required")
        self.user_id = user_id or str(uuid.uuid4())
        self.username = username
        self.email = email

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username}, email={self.email})"


class DuplicateUserError(Exception):
    """Raised when attempting to register a user that already exists."""
    pass