"""Domain layer: core entities, value objects and domain-specific errors.

This module has zero dependencies on any other layer. It defines the
ubiquitous language of the "user registration" feature.
"""

import hashlib
import uuid


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidUserDataError(DomainError):
    """Raised when user supplied data violates domain invariants."""


class EmailAlreadyRegisteredError(DomainError):
    """Raised when attempting to register an email that already exists."""


class PasswordHasher:
    """Encapsulates the domain rule for turning a raw password into a hash.

    Kept inside the domain layer because "how a password is represented"
    is a business rule, even though the concrete algorithm is simple.
    """

    @staticmethod
    def hash_password(raw_password: str) -> str:
        """Return a deterministic, salted-looking hash for storage."""
        if not raw_password or len(raw_password) < 6:
            raise InvalidUserDataError("Password must be at least 6 characters long.")
        digest = hashlib.sha256(raw_password.encode("utf-8")).hexdigest()
        return f"sha256${digest}"


class User:
    """Represents a registered user within the system.

    This is the central domain entity. It knows how to validate its own
    invariants but knows nothing about databases, HTTP, or frameworks.
    """

    def __init__(self, username: str, email: str, password_hash: str, user_id: str = None):
        self._validate(username, email)
        self.id = user_id or str(uuid.uuid4())
        self.username = username
        self.email = email.lower()
        self.password_hash = password_hash

    @staticmethod
    def _validate(username: str, email: str) -> None:
        if not username or len(username.strip()) == 0:
            raise InvalidUserDataError("Username must not be empty.")
        if not email or "@" not in email:
            raise InvalidUserDataError("Email must be a valid address.")

    def to_public_dict(self) -> dict:
        """Return a representation safe to expose outside the domain."""
        return {"id": self.id, "username": self.username, "email": self.email}

    def __repr__(self):
        return f"User(id={self.id!r}, username={self.username!r}, email={self.email!r})"