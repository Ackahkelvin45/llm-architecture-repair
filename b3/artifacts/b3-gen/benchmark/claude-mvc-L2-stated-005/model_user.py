import hashlib


class User:
    """Represents a registered user of the system.

    properties: username, password_hash
    """

    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash


class UserRepository:
    """In-memory persistence layer for User entities."""

    def __init__(self):
        self._users = {}

    def add(self, user):
        self._users[user.username] = user

    def find_by_username(self, username):
        return self._users.get(username)

    def exists(self, username):
        return username in self._users


def hash_password(password):
    """Utility hashing function kept in the model layer (pure data transformation)."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()