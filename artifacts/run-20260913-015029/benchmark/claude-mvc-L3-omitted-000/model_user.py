"""Domain model layer for the user registration MVC example.

This module defines the core entity (`User`) and a simple in-memory
repository (`UserRepository`) used to persist users. It has no
knowledge of business rules -- those live in the service layer.
"""

import hashlib
import itertools


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that already exists."""
    pass


class User:
    """Represents a registered user of the system.

    Attributes:
        user_id (int): Unique identifier assigned by the repository.
        username (str): Unique username chosen by the user.
        email (str): Contact email address.
        password_hash (str): SHA-256 hash of the user's password.
    """

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @staticmethod
    def hash_password(raw_password):
        """Return a deterministic SHA-256 hash for a plaintext password."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    def to_dict(self):
        """Serialize the user to a plain dict (never exposes the raw password)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r})"


class UserRepository:
    """In-memory storage for `User` objects.

    Acts as the persistence boundary for the model layer. In a real
    application this would wrap a database; here a dict suffices.
    """

    def __init__(self):
        self._users_by_username = {}
        self._id_counter = itertools.count(1)

    def exists(self, username):
        """Return True if a user with the given username is already stored."""
        return username in self._users_by_username

    def add_user(self, username, email, password_hash):
        """Create and persist a new User, returning the created instance.

        Raises:
            UserAlreadyExistsError: if the username is already taken.
        """
        if self.exists(username):
            raise UserAlreadyExistsError(f"Username '{username}' is already taken.")

        user_id = next(self._id_counter)
        user = User(user_id, username, email, password_hash)
        self._users_by_username[username] = user
        return user

    def get_by_username(self, username):
        """Fetch a user by username, or return None if not found."""
        return self._users_by_username.get(username)

    def all_users(self):
        """Return a list of all stored users."""
        return list(self._users_by_username.values())