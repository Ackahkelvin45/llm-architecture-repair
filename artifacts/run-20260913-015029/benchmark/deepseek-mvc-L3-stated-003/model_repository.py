"""In-memory storage abstraction for user entities."""

from typing import Dict, Optional

from model_user import User


class UserRepository:
    """Stores and retrieves User entities.

    Keeps a simple dictionary keyed by username so the service layer can
    persist and look up accounts without knowing the storage details.
    """

    def __init__(self):
        """Create an empty repository."""
        self._users: Dict[str, User] = {}

    def add(self, user: User) -> None:
        """Persist a new user in the repository."""
        self._users[user.username] = user

    def get(self, username: str) -> Optional[User]:
        """Fetch a user by username, or None when absent."""
        return self._users.get(username)

    def exists(self, username: str) -> bool:
        """Return whether a username is already registered."""
        return username in self._users

    def all_users(self) -> list:
        """Return every stored user as a list."""
        return list(self._users.values())