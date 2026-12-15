"""Data access layer: in-memory storage for User entities."""

from model_entity import User, ValidationError


class DuplicateUserError(Exception):
    """Raised when attempting to register a username or email that already exists."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class UserRepository:
    """In-memory repository responsible for persisting and retrieving User entities.

    In a real system this would wrap a database connection; here it uses
    a simple dictionary to keep the example self-contained and dependency-free.
    """

    def __init__(self):
        self._users_by_id = {}
        self._users_by_username = {}
        self._next_id = 1

    def add(self, username: str, email: str, password_hash: str) -> User:
        """Persist a new user, enforcing username uniqueness."""
        if username in self._users_by_username:
            raise DuplicateUserError(f"Username '{username}' is already taken.")

        user = User(self._next_id, username, email, password_hash)
        self._users_by_id[user.user_id] = user
        self._users_by_username[username] = user
        self._next_id += 1
        return user

    def get_by_username(self, username: str):
        """Return the User with the given username, or None if not found."""
        return self._users_by_username.get(username)

    def get_by_id(self, user_id: int):
        """Return the User with the given id, or None if not found."""
        return self._users_by_id.get(user_id)

    def count(self) -> int:
        """Return the number of registered users."""
        return len(self._users_by_id)