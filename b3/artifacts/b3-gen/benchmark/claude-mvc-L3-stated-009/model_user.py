"""Model layer: domain entities and persistence for user accounts."""

import hashlib


class User:
    """Represents a registered user of the system.

    properties: username
    """

    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash

    def verify_password(self, password):
        return self.password_hash == hashlib.sha256(password.encode()).hexdigest()


class UserRepository:
    """In-memory storage for User entities.

    properties: none
    """

    def __init__(self):
        self._users = {}

    def add_user(self, username, password):
        if username in self._users:
            raise ValueError("User already exists")
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        user = User(username, password_hash)
        self._users[username] = user
        return user

    def get_user(self, username):
        return self._users.get(username)