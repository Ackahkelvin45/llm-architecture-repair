"""Domain layer: core business entities for the Hexagonal Architecture.

This module has no dependencies on ports or adapters; it represents the
innermost hexagon (the pure business model).
"""

import uuid


class User:
    """Represents a registered user within the system.

    This is a plain domain entity with no infrastructure concerns.
    """

    def __init__(self, username: str, email: str, password_hash: str, user_id: str = None):
        self.user_id = user_id or str(uuid.uuid4())
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username}, email={self.email})"


class DomainError(Exception):
    """Base exception for domain rule violations."""
    pass


class DuplicateUserError(DomainError):
    """Raised when a user with the same email already exists."""
    pass