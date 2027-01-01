"""Infrastructure layer: concrete adapters implementing application ports.

Includes an in-memory user repository, a simple password hasher, and a
sequential id generator. In a real system these would talk to a
database, a crypto library, or a UUID generator respectively.
"""

import hashlib
import itertools
from typing import Dict, Optional

from domain_entity import User, Email
from application_ports import UserRepository, PasswordHasher, IdGenerator


class InMemoryUserRepository(UserRepository):
    """A UserRepository implementation backed by a plain Python dict."""

    def __init__(self):
        self._by_email: Dict[str, User] = {}

    def find_by_email(self, email: Email) -> Optional[User]:
        """Return the stored user matching email, or None."""
        return self._by_email.get(email.address)

    def save(self, user: User) -> None:
        """Store the user keyed by its normalized email address."""
        self._by_email[user.email.address] = user


class Sha256PasswordHasher(PasswordHasher):
    """A PasswordHasher implementation using salted SHA-256 digests."""

    def __init__(self, salt: str = "clean-architecture-salt"):
        self._salt = salt

    def hash(self, raw_password: str) -> str:
        """Return the salted SHA-256 hex digest of raw_password."""
        payload = (self._salt + raw_password).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    def verify(self, raw_password: str, hashed_password: str) -> bool:
        """Return True if raw_password hashes to hashed_password."""
        return self.hash(raw_password) == hashed_password


class SequentialIdGenerator(IdGenerator):
    """An IdGenerator implementation producing incrementing integer ids."""

    def __init__(self):
        self._counter = itertools.count(1)

    def new_id(self) -> str:
        """Return the next sequential id as a string."""
        return str(next(self._counter))