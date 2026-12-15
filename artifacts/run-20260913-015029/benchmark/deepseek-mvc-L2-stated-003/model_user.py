"""Domain model for user accounts.

properties: authenticated
"""

from __future__ import annotations

import hashlib
import hmac
import os
from dataclasses import dataclass, field
from typing import Dict, Optional


@dataclass
class User:
    """Represents an application user account.

    properties: authenticated
    """

    username: str
    password_hash: str
    salt: str
    is_authenticated: bool = False

    def verify_password(self, password: str) -> bool:
        """Check a plaintext password against the stored hash."""
        candidate = hashlib.sha256((self.salt + password).encode("utf-8")).hexdigest()
        return hmac.compare_digest(candidate, self.password_hash)

    def mark_authenticated(self) -> None:
        """Flag this user as having an active authenticated session."""
        self.is_authenticated = True

    def clear_authentication(self) -> None:
        """Drop the authenticated flag on logout."""
        self.is_authenticated = False


class UserRepository:
    """In-memory persistence gateway for User entities."""

    def __init__(self) -> None:
        self._users: Dict[str, User] = {}

    @staticmethod
    def _hash(password: str, salt: str) -> str:
        return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()

    def add(self, username: str, password: str) -> User:
        """Create and store a new user, returning the entity."""
        salt = os.urandom(8).hex()
        user = User(
            username=username,
            password_hash=self._hash(password, salt),
            salt=salt,
        )
        self._users[username] = user
        return user

    def find(self, username: str) -> Optional[User]:
        """Look up a user by username, or None."""
        return self._users.get(username)

    def all_users(self) -> Dict[str, User]:
        """Return all stored users keyed by username."""
        return dict(self._users)