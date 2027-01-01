"""Infrastructure layer: concrete implementations of application ports.

This module provides an in-memory user repository, a simple hashlib
based password hasher, and a sequential id generator. These could be
swapped for a database-backed or cryptographically stronger
implementation without touching the application or domain layers.
"""

import hashlib
import itertools
from typing import Dict, Optional

from domain_entities import User, Email
from application_interfaces import UserRepository, PasswordHasher, IdGenerator


class InMemoryUserRepository(UserRepository):
    """A volatile, dictionary-backed implementation of UserRepository."""

    def __init__(self):
        self._users_by_email: Dict[str, User] = {}

    def exists_by_email(self, email: Email) -> bool:
        """Return True if the email key already maps to a stored user."""
        return email.address in self._users_by_email

    def save(self, user: User) -> None:
        """Store the user keyed by its normalized email address."""
        self._users_by_email[user.email.address] = user

    def find_by_email(self, email: Email) -> Optional[User]:
        """Look up a user by its normalized email address."""
        return self._users_by_email.get(email.address)


class Sha256PasswordHasher(PasswordHasher):
    """Password hasher using salted SHA-256 (stdlib hashlib only)."""

    _SALT = "clean-architecture-demo-salt"

    def hash(self, plain_text: str) -> str:
        """Return the hex digest of the salted password."""
        salted = f"{self._SALT}:{plain_text}".encode("utf-8")
        return hashlib.sha256(salted).hexdigest()

    def verify(self, plain_text: str, hashed: str) -> bool:
        """Return True if hashing plain_text reproduces the given hash."""
        return self.hash(plain_text) == hashed


class SequentialIdGenerator(IdGenerator):
    """Generates simple, incrementing string identifiers."""

    def __init__(self):
        self._counter = itertools.count(1)

    def new_id(self) -> str:
        """Return the next sequential id as a string."""
        return f"user-{next(self._counter)}"