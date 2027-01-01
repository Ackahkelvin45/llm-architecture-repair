"""Model layer: domain entities and persistence for the user registration feature."""

import hashlib
import itertools


class User:
    """Represents a registered user entity with its core attributes."""

    _id_counter = itertools.count(1)

    def __init__(self, username: str, email: str, password_hash: str):
        self.id = next(User._id_counter)
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self) -> dict:
        """Return a serializable representation of the user (never expose the hash)."""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
        }


class UserRepository:
    """In-memory persistence store for User entities."""

    def __init__(self):
        self._users_by_id = {}
        self._username_index = {}
        self._email_index = {}

    def add(self, user: User) -> None:
        """Persist a new user and update lookup indexes."""
        self._users_by_id[user.id] = user
        self._username_index[user.username.lower()] = user.id
        self._email_index[user.email.lower()] = user.id

    def find_by_username(self, username: str):
        """Return the user matching the given username, or None."""
        user_id = self._username_index.get(username.lower())
        return self._users_by_id.get(user_id)

    def find_by_email(self, email: str):
        """Return the user matching the given email, or None."""
        user_id = self._email_index.get(email.lower())
        return self._users_by_id.get(user_id)

    def all(self):
        """Return all stored users."""
        return list(self._users_by_id.values())


class PasswordHasher:
    """Encapsulates the password hashing strategy used by the model layer."""

    @staticmethod
    def hash(raw_password: str) -> str:
        """Return a deterministic sha256 hash of the supplied raw password."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()