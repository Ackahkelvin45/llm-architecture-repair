"""Core domain module.

Contains the pure business entities and domain-level exceptions for the
User Registration feature. This module has zero dependencies on ports or
adapters, staying true to the hexagonal architecture's core isolation rule.
"""

import uuid
import hashlib


class DomainError(Exception):
    """Raised when a business rule of the core domain is violated."""


class User:
    """Represents a registered user within the system.

    This is a plain domain entity: it knows nothing about databases,
    web frameworks, or any outside infrastructure concern.
    """

    def __init__(self, username: str, email: str, password: str):
        if not username or not email or not password:
            raise DomainError("username, email and password are required")

        self.id = str(uuid.uuid4())
        self.username = username
        self.email = email
        self.password_hash = self._hash_password(password)

    @staticmethod
    def _hash_password(password: str) -> str:
        """Hashes a password using sha256 (kept simple, no third-party libs)."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def check_password(self, password: str) -> bool:
        """Verifies whether the supplied password matches the stored hash."""
        return self.password_hash == self._hash_password(password)

    def __repr__(self):
        return f"User(id={self.id}, username={self.username}, email={self.email})"