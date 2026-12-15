"""Infrastructure layer: concrete adapters implementing application ports.

Contains an in-memory user repository, a simple password hasher, and an
id generator. These would typically be swapped for real databases and
cryptographic libraries in production.
"""

import hashlib
import itertools
import uuid
from typing import Dict, Optional

from application_ports import UserRepositoryPort, PasswordHasherPort, IdGeneratorPort
from domain_entity import User


class InMemoryUserRepository(UserRepositoryPort):
    """A simple dictionary-backed implementation of UserRepositoryPort."""

    def __init__(self):
        self._by_id: Dict[str, User] = {}
        self._by_email: Dict[str, User] = {}

    def save(self, user: User) -> None:
        """Store the user, indexing by both id and email."""
        self._by_id[user.user_id] = user
        self._by_email[user.email] = user

    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user with the given email, if any."""
        return self._by_email.get(email)

    def find_by_id(self, user_id: str) -> Optional[User]:
        """Return the user with the given id, if any."""
        return self._by_id.get(user_id)


class Sha256PasswordHasher(PasswordHasherPort):
    """A basic (non-production-grade) SHA-256 based password hasher."""

    _SALT = "clean_architecture_demo_salt"

    def hash(self, raw_password: str) -> str:
        """Return the salted SHA-256 hex digest of the password."""
        salted = f"{self._SALT}:{raw_password}".encode("utf-8")
        return hashlib.sha256(salted).hexdigest()

    def verify(self, raw_password: str, password_hash: str) -> bool:
        """Check whether raw_password hashes to password_hash."""
        return self.hash(raw_password) == password_hash


class UuidIdGenerator(IdGeneratorPort):
    """Generates unique identifiers using the uuid4 standard library function."""

    def new_id(self) -> str:
        """Return a new UUID4 string."""
        return str(uuid.uuid4())


class SequentialIdGenerator(IdGeneratorPort):
    """Generates simple sequential ids, useful for deterministic tests."""

    def __init__(self, prefix: str = "user"):
        self._prefix = prefix
        self._counter = itertools.count(start=1)

    def new_id(self) -> str:
        """Return the next sequential id, e.g. 'user-1', 'user-2', ..."""
        return f"{self._prefix}-{next(self._counter)}"