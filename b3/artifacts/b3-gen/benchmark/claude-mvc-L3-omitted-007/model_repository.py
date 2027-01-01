"""Persistence module providing an in-memory user store."""

from model_entity import User


class UserRepository:
    """In-memory repository responsible for storing and retrieving User entities."""

    def __init__(self):
        self._users_by_id = {}
        self._users_by_username = {}

    def add(self, user: User) -> None:
        """Persist a new user, indexing it by id and username."""
        self._users_by_id[user.user_id] = user
        self._users_by_username[user.username] = user

    def get_by_username(self, username: str):
        """Return the User with the given username, or None if not found."""
        return self._users_by_username.get(username)

    def get_by_id(self, user_id: str):
        """Return the User with the given id, or None if not found."""
        return self._users_by_id.get(user_id)

    def exists(self, username: str) -> bool:
        """Return True if a user with the given username is already stored."""
        return username in self._users_by_username