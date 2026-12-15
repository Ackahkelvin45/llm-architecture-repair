"""Model layer: domain entities and persistence for users."""
import hashlib


class User:
    """Represents a registered user.

    properties: username, password_hash
    """

    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash


class UserRepository:
    """In-memory repository for storing and retrieving User entities."""

    def __init__(self):
        self._users = {}

    def add(self, user):
        self._users[user.username] = user

    def get(self, username):
        return self._users.get(username)

    def exists(self, username):
        return username in self._users

    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()