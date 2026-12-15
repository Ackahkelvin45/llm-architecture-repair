"""In-memory repository for user records.

This module is part of the model layer and must not import the controller
or view layers.
"""

from model_user import User


class UserRepository:
    """Stores and retrieves user objects."""

    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def add(self, user: User) -> None:
        """Persist a user in the repository."""
        self._users[user.username] = user

    def find_by_username(self, username: str) -> User | None:
        """Return the user with the given username, or None."""
        return self._users.get(username)