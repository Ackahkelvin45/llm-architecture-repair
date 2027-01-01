"""model_user.py"""
import hashlib


class User:
    """Domain entity representing a registered user.

    properties: username
    """

    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash

    def verify_password(self, raw_password):
        """Return True if the supplied raw password matches the stored hash."""
        return self.password_hash == User.hash_password(raw_password)

    @staticmethod
    def hash_password(raw_password):
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


class UserStore:
    """In-memory persistence for User entities.

    properties: users
    """

    def __init__(self):
        self.users = {}

    def add(self, user):
        if user.username in self.users:
            raise ValueError("User already exists")
        self.users[user.username] = user

    def get(self, username):
        return self.users.get(username)