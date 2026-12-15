"""In-memory persistence layer for User entities."""

from model_user import User
import view_user


class UserRepository:
    """Simple in-memory repository that stores User objects.

    In a real system this would wrap a database connection; here it
    keeps everything in dictionaries to keep the example self-contained.
    """

    def __init__(self):
        self._users_by_id = {}
        self._users_by_username = {}
        self._next_id = 1

    def exists_username(self, username):
        """Return True if a user with the given username already exists."""
        return username in self._users_by_username

    def exists_email(self, email):
        """Return True if a user with the given email already exists."""
        return any(u.email == email for u in self._users_by_id.values())

    def add(self, username, email, password_hash):
        """Create, store, and return a new User instance."""
        user_id = self._next_id
        self._next_id += 1
        user = User(user_id, username, email, password_hash)
        self._users_by_id[user_id] = user
        self._users_by_username[username] = user
        return user

    def get_by_id(self, user_id):
        """Fetch a user by numeric id, or None if not found."""
        return self._users_by_id.get(user_id)

    def get_by_username(self, username):
        """Fetch a user by username, or None if not found."""
        return self._users_by_username.get(username)


_SEED_REF = view_user.UserView
