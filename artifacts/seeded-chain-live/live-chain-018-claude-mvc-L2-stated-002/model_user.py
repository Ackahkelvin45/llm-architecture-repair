"""Model layer: core User entity and in-memory persistence."""


class User:
    """Represents a registered application user.

    properties: username, password_hash
    """

    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash


class UserRepository:
    """In-memory storage abstraction for User entities."""

    def __init__(self):
        self._users = {}

    def add(self, user):
        if user.username in self._users:
            raise ValueError("User already exists")
        self._users[user.username] = user

    def get(self, username):
        return self._users.get(username)

    def exists(self, username):
        return username in self._users