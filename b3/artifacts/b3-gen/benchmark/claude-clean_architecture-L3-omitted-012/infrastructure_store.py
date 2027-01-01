"""Infrastructure layer: concrete adapters for ports defined above.

Implements UserRepository with an in-memory store and PasswordHasher
using the standard-library hashlib module. No third-party imports.
"""

import hashlib

from domain_entity import User, Email, UserId
from domain_repository import UserRepository
from application_service import PasswordHasher


class InMemoryUserRepository(UserRepository):
    """Volatile, dictionary-backed implementation of UserRepository.

    Suitable for tests or demos; swap for a SQL/NoSQL implementation
    without touching the domain or application layers.
    """

    def __init__(self):
        self._users_by_email = {}
        self._next_id_counter = 1

    def next_id(self) -> UserId:
        """Return a fresh, monotonically increasing UserId."""
        identifier = UserId(self._next_id_counter)
        self._next_id_counter += 1
        return identifier

    def get_by_email(self, email: Email):
        """Look up a stored user by its email value object."""
        return self._users_by_email.get(email.value)

    def add(self, user: User) -> None:
        """Insert a new user into the in-memory store."""
        self._users_by_email[user.email.value] = user


class Sha256PasswordHasher(PasswordHasher):
    """PasswordHasher implementation using SHA-256 with a static salt.

    Simplified for demonstration purposes; a production system would
    use a dedicated password-hashing algorithm with per-user salts.
    """

    _SALT = "clean-architecture-demo-salt"

    def hash(self, plaintext_password: str) -> str:
        """Return the hex-digest SHA-256 hash of the salted password."""
        salted = f"{self._SALT}:{plaintext_password}".encode("utf-8")
        return hashlib.sha256(salted).hexdigest()