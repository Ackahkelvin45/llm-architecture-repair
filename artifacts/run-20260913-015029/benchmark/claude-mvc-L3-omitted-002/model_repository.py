"""Model layer: in-memory persistence for User entities."""
from model_user import User


class UserRepository:
    """Simple in-memory repository that stores and retrieves User objects."""

    def __init__(self):
        self._users = {}
        self._next_id = 1

    def exists_username(self, username):
        """Return True if a user with the given username already exists."""
        return any(u.username == username for u in self._users.values())

    def exists_email(self, email):
        """Return True if a user with the given email already exists."""
        return any(u.email == email for u in self._users.values())

    def add(self, username, email, password_hash):
        """Create and persist a new User, returning the created instance."""
        user = User(self._next_id, username, email, password_hash)
        self._users[user.user_id] = user
        self._next_id += 1
        return user

    def get_by_username(self, username):
        """Fetch a user by username, or None if not found."""
        for u in self._users.values():
            if u.username == username:
                return u
        return None

    def all(self):
        """Return all stored users as a list."""
        return list(self._users.values())