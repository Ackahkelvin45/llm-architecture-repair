"""Model layer: defines the User entity and an in-memory repository."""

import hashlib
import uuid


class User:
    """Represents a registered user in the system.

    Attributes:
        user_id (str): Unique identifier for the user.
        username (str): The chosen username.
        email (str): The user's email address.
        password_hash (str): SHA-256 hash of the user's password.
    """

    def __init__(self, username: str, email: str, password_hash: str, user_id: str = None):
        self.user_id = user_id or str(uuid.uuid4())
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self) -> dict:
        """Return a dictionary representation safe for external exposure."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }

    @staticmethod
    def hash_password(raw_password: str) -> str:
        """Hash a plaintext password using SHA-256."""
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()


class UserRepository:
    """In-memory storage for User objects, simulating a persistence layer."""

    def __init__(self):
        self._users_by_id = {}
        self._users_by_username = {}

    def save(self, user: User) -> None:
        """Persist a user object into the in-memory store."""
        self._users_by_id[user.user_id] = user
        self._users_by_username[user.username] = user

    def find_by_username(self, username: str):
        """Return a user by username, or None if not found."""
        return self._users_by_username.get(username)

    def find_by_id(self, user_id: str):
        """Return a user by id, or None if not found."""
        return self._users_by_id.get(user_id)

    def exists(self, username: str) -> bool:
        """Check whether a username is already registered."""
        return username in self._users_by_username