"""Model layer: defines the User entity and repository for persistence."""

import hashlib
import itertools


class User:
    """Represents a registered user in the system."""

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self):
        """Return a dictionary representation of the user (without password)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }

    @staticmethod
    def hash_password(password):
        """Hash a plaintext password using SHA-256."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()


class UserRepository:
    """In-memory repository responsible for storing and retrieving User objects."""

    _id_counter = itertools.count(1)

    def __init__(self):
        self._users_by_id = {}
        self._users_by_username = {}

    def add(self, username, email, password_hash):
        """Create and store a new user, returning the created User instance."""
        user_id = next(UserRepository._id_counter)
        user = User(user_id, username, email, password_hash)
        self._users_by_id[user_id] = user
        self._users_by_username[username] = user
        return user

    def get_by_username(self, username):
        """Retrieve a user by username, or None if not found."""
        return self._users_by_username.get(username)

    def exists(self, username):
        """Check whether a username is already taken."""
        return username in self._users_by_username