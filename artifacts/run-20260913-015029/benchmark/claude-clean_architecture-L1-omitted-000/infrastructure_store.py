"""Infrastructure layer: concrete implementations of application ports.

Contains an in-memory repository (standing in for a real database) and a
simple deterministic password hasher (standing in for a real crypto
library). Both implement interfaces defined in application_interfaces.py,
keeping infrastructure details isolated from business logic.
"""

import hashlib
import itertools
from typing import Dict, Optional

from application_interfaces import PasswordHasher, UserRepository
from domain_entity import User


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of UserRepository.

    Suitable for tests and demos; stores users in a plain dict keyed by id
    and indexes emails for quick lookup.
    """

    def __init__(self) -> None:
        self._users_by_id: Dict[str, User] = {}
        self._users_by_email: Dict[str, User] = {}
        self._id_counter = itertools.count(1)

    def save(self, user: User) -> None:
        """Store the user in both internal indexes."""
        self._users_by_id[user.user_id] = user
        self._users_by_email[user.email] = user

    def find_by_email(self, email: str) -> Optional[User]:
        """Look up a user by email, returning None if absent."""
        return self._users_by_email.get(email)

    def next_id(self) -> str:
        """Generate the next sequential user id as a string."""
        return f"user-{next(self._id_counter)}"


class Sha256PasswordHasher(PasswordHasher):
    """A basic SHA-256-based password hasher.

    Not suitable for production use (a real system should use a salted,
    slow hash like bcrypt/argon2), but demonstrates the infrastructure
    role of implementing the PasswordHasher port without third-party
    dependencies.
    """

    def hash(self, raw_password: str) -> str:
        """Return the hex-encoded SHA-256 digest of the password."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    def verify(self, raw_password: str, password_hash: str) -> bool:
        """Return True if hashing raw_password matches password_hash."""
        return self.hash(raw_password) == password_hash