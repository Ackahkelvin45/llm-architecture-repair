"""Infrastructure layer: concrete adapters implementing application ports.

Provides an in-memory repository and a simple password hasher. Both
implement the interfaces declared in the application layer, allowing
them to be swapped out without touching business logic.
"""

import hashlib

from application_service import UserRepositoryInterface, PasswordHasherInterface
from domain_entity import User, Email


class InMemoryUserRepository(UserRepositoryInterface):
    """A non-persistent, in-memory implementation of the user repository port.

    Suitable for tests and demos; stores users in a plain dictionary.
    """

    def __init__(self):
        self._by_id = {}
        self._by_email = {}
        self._by_username = {}

    def find_by_email(self, email: Email):
        return self._by_email.get(email.address)

    def find_by_username(self, username: str):
        return self._by_username.get(username)

    def save(self, user: User) -> None:
        self._by_id[user.id] = user
        self._by_email[user.email.address] = user
        self._by_username[user.username] = user

    def all_users(self):
        """Returns a snapshot list of all stored users (helper for demos/tests)."""
        return list(self._by_id.values())


class Sha256PasswordHasher(PasswordHasherInterface):
    """A simple SHA-256 based password hasher.

    Not suitable for real production use (no salting/stretching), but
    demonstrates fulfilling the PasswordHasherInterface port.
    """

    def hash(self, raw_password: str) -> str:
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()