"""Infrastructure adapters implementing the application ports."""

import hashlib
from typing import Dict, List, Optional

from application_port import UserRepository, PasswordHasher
from domain_entity import User


class InMemoryUserRepository(UserRepository):
    """In-memory persistence adapter for users."""

    def __init__(self) -> None:
        self._users: Dict[str, User] = {}
        self._index: Dict[str, List[str]] = {"username": [], "email": []}

    def find_by_username(self, username: str) -> Optional[User]:
        """Return the user whose username normalises to the given value."""
        for user in self._users.values():
            if user.username == username.strip().lower():
                return user
        return None

    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user whose email normalises to the given value."""
        for user in self._users.values():
            if user.email == email.strip().lower():
                return user
        return None

    def save(self, user: User) -> None:
        """Store the user keyed by identity."""
        self._users[user.id] = user


class Sha256PasswordHasher(PasswordHasher):
    """Password hashing adapter using the standard library only."""

    def hash(self, password: str) -> str:
        """Return the hex-encoded SHA-256 digest of the password."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()