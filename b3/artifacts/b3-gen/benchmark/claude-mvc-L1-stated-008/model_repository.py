"""In-memory persistence for User entities.

Part of the model layer. Must not import controller or view modules.
"""

from model_user import User, UserValidationError


class UserRepository:
    """Provides storage and retrieval operations for User entities.

    This is a simple in-memory repository used to simulate persistence
    without any external dependencies.
    """

    def __init__(self):
        self._users_by_username = {}

    def exists(self, username: str) -> bool:
        """Return True if a user with the given username already exists."""
        return username in self._users_by_username

    def add(self, user: User) -> None:
        """Persist a new user, raising if the username is already taken."""
        if self.exists(user.username):
            raise UserValidationError(
                f"Username '{user.username}' is already registered."
            )
        self._users_by_username[user.username] = user

    def get_by_username(self, username: str) -> User:
        """Retrieve a user by username or raise KeyError if absent."""
        return self._users_by_username[username]

    def count(self) -> int:
        """Return the total number of stored users."""
        return len(self._users_by_username)