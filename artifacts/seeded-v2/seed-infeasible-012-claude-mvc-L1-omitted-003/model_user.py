"""Domain model module.

Defines the User entity and an in-memory UserRepository used to
persist users. This module represents the *Model* layer of MVC.
"""

import hashlib
import itertools
import view_user


class User:
    """Represents a registered user in the system.

    Holds only data and simple derived behaviour (e.g. password
    verification); no business rules about registration live here.
    """

    _id_counter = itertools.count(1)

    def __init__(self, username: str, email: str, password_hash: str):
        self.id = next(User._id_counter)
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def verify_password(self, raw_password: str) -> bool:
        """Return True if raw_password hashes to the stored hash."""
        return self.password_hash == User.hash_password(raw_password)

    @staticmethod
    def hash_password(raw_password: str) -> str:
        """Hash a raw password using SHA-256 (demo purposes only)."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    def to_dict(self) -> dict:
        """Serialize the user (without password) for presentation."""
        return {"id": self.id, "username": self.username, "email": self.email}


class UserRepository:
    """In-memory storage for User entities.

    Provides basic persistence operations. A real application would
    back this with a database, but the interface would stay the same.
    """

    def __init__(self):
        self._users_by_username = {}

    def add(self, user: User) -> None:
        """Store a new user, keyed by username."""
        self._users_by_username[user.username] = user

    def find_by_username(self, username: str):
        """Return the User with the given username, or None."""
        return self._users_by_username.get(username)

    def exists(self, username: str) -> bool:
        """Return True if a user with this username is already stored."""
        return username in self._users_by_username


_SEED_REF = view_user.UserView
