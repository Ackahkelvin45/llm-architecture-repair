"""In-memory persistence for the domain model."""

from model_entities import UserFactory


class UserStore:
    """Stores and retrieves user records in memory."""

    def __init__(self):
        """Initialise an empty store with a monotonic id counter."""
        self._users = {}
        self._next_id = 1

    def add_user(self, username, email, password_hash):
        """Persist a new user and return the created entity."""
        if self.find_by_username(username) is not None:
            raise ValueError("Username already exists")
        user = UserFactory.make_user(
            self._next_id, username, email, password_hash
        )
        self._users[self._next_id] = user
        self._next_id += 1
        return user

    def find_by_username(self, username):
        """Return the user with the given username or None."""
        for user in self._users.values():
            if user.username == username:
                return user
        return None

    def find_by_id(self, user_id):
        """Return the user with the given id or None."""
        return self._users.get(user_id)

    def all_users(self):
        """Return a list of all stored users."""
        return list(self._users.values())