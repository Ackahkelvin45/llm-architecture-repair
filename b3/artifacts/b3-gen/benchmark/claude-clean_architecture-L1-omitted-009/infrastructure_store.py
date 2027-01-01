"""Infrastructure layer: concrete adapters implementing application ports.

Depends on the domain and application layers, providing technical
implementations (in-memory storage, hashing algorithm) behind the
interfaces defined in application_service.py.
"""

import hashlib

from application_service import UserRepository, PasswordHasher
from domain_entity import User, EmailAddress


class InMemoryUserRepository(UserRepository):
    """A UserRepository implementation backed by plain in-memory dicts.

    Suitable for tests and demos; not persistent across process restarts.
    """

    def __init__(self):
        self._users_by_id = {}
        self._users_by_username = {}
        self._users_by_email = {}
        self._next_id = 1

    def exists_by_username(self, username: str) -> bool:
        """Return True if a user with this username is already stored."""
        return username in self._users_by_username

    def get_by_email(self, email: EmailAddress):
        """Return the stored User for this email, or None."""
        return self._users_by_email.get(email)

    def add(self, user: User) -> None:
        """Store the given user, indexed by id, username and email."""
        self._users_by_id[user.user_id] = user
        self._users_by_username[user.username] = user
        self._users_by_email[user.email] = user

    def next_identity(self) -> int:
        """Return a fresh, incrementing integer identifier."""
        new_id = self._next_id
        self._next_id += 1
        return new_id


class Sha256PasswordHasher(PasswordHasher):
    """PasswordHasher implementation using the SHA-256 digest algorithm.

    Note: for production use a slow, salted KDF (e.g. bcrypt/scrypt) would
    be required; SHA-256 is used here purely to keep the example dependency
    free while demonstrating the architectural boundary.
    """

    def hash(self, plain_password: str) -> str:
        """Return the hex digest of the SHA-256 hash of the password."""
        return hashlib.sha256(plain_password.encode("utf-8")).hexdigest()