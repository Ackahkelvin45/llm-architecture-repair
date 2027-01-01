"""Infrastructure layer: concrete adapters for persistence and hashing."""

import hashlib

from domain_entity import User
from domain_repository import UserRepository
from application_service import PasswordHasher


class InMemoryUserRepository(UserRepository):
    """In-memory implementation of the UserRepository port.

    Stores users in a simple dictionary; suitable for tests and demos,
    standing in for a real database adapter.
    """

    def __init__(self):
        self._users_by_id = {}
        self._username_index = {}
        self._email_index = {}

    def add(self, user: User) -> None:
        """Persist a new user into the in-memory store."""
        self._users_by_id[user.id] = user
        self._username_index[user.username.lower()] = user.id
        self._email_index[user.email.value] = user.id

    def exists_by_username(self, username: str) -> bool:
        """Check whether a username is already registered."""
        return username.lower() in self._username_index

    def exists_by_email(self, email: str) -> bool:
        """Check whether an email is already registered."""
        return email.lower() in self._email_index

    def get_by_username(self, username: str):
        """Look up a user by username, returning None if absent."""
        user_id = self._username_index.get(username.lower())
        return self._users_by_id.get(user_id) if user_id else None


class Sha256PasswordHasher(PasswordHasher):
    """Concrete password hasher using SHA-256 with a static salt.

    Real systems should use a slow, salted KDF (e.g. bcrypt/argon2); this
    simple implementation exists only to avoid third-party dependencies.
    """

    def __init__(self, salt: str = "clean-architecture-demo"):
        self._salt = salt

    def hash(self, raw_password: str) -> str:
        """Return a hex-encoded SHA-256 hash of the salted password."""
        payload = (self._salt + raw_password).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()