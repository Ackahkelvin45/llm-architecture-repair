"""Model layer: in-memory persistence for User entities."""

from model_user import User


class UserRepository:
    """Provides storage and retrieval operations for User entities.

    In a real application this would talk to a database; here it uses
    an in-memory dictionary to keep the example self-contained.
    """

    def __init__(self):
        self._users_by_id = {}
        self._users_by_username = {}
        self._next_id = 1

    def username_exists(self, username):
        """Return True if a user with the given username already exists."""
        return username in self._users_by_username

    def add_user(self, username, email, password_hash):
        """Create and store a new User, returning the created entity."""
        user_id = self._next_id
        self._next_id += 1
        user = User(user_id, username, email, password_hash)
        self._users_by_id[user_id] = user
        self._users_by_username[username] = user
        return user

    def get_by_username(self, username):
        """Fetch a user by username, or None if not found."""
        return self._users_by_username.get(username)

    def get_by_id(self, user_id):
        """Fetch a user by numeric id, or None if not found."""
        return self._users_by_id.get(user_id)

    def all_users(self):
        """Return a list of all stored users."""
        return list(self._users_by_id.values())