"""Persistence module for user data (in-memory store).

This module represents the data-access portion of the model layer.
It only imports from other model modules, never from view or controller.
"""

from model_user import User


class DuplicateUserError(Exception):
    """Raised when attempting to register a username that already exists."""
    pass


class UserRepository:
    """In-memory repository responsible for storing and retrieving User entities.

    Acts as the persistence boundary within the model layer.
    """

    def __init__(self):
        self._users_by_username = {}
        self._next_id = 1

    def exists(self, username: str) -> bool:
        return username in self._users_by_username

    def add(self, username: str, password_hash: str, email: str) -> User:
        """Create and persist a new User, enforcing username uniqueness."""
        if self.exists(username):
            raise DuplicateUserError(f"Username '{username}' is already taken.")

        user = User(
            user_id=self._next_id,
            username=username,
            password_hash=password_hash,
            email=email,
        )
        self._users_by_username[username] = user
        self._next_id += 1
        return user

    def get(self, username: str) -> User:
        return self._users_by_username.get(username)

    def all_users(self):
        return list(self._users_by_username.values())