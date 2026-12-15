"""Model layer: domain entity and in-memory persistence for users."""


class User:
    """Represents a registered user in the system."""

    def __init__(self, username: str, email: str, password_hash: str):
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(username={self.username!r}, email={self.email!r})"


class UserRepository:
    """In-memory repository responsible for storing and retrieving User objects."""

    def __init__(self):
        self._users = {}

    def add_user(self, user: User) -> None:
        """Persist a new user keyed by username."""
        self._users[user.username] = user

    def get_user_by_username(self, username: str):
        """Return the user with the given username, or None if not found."""
        return self._users.get(username)

    def exists(self, username: str) -> bool:
        """Check whether a username is already taken."""
        return username in self._users

    def all_users(self):
        """Return a list of all stored users."""
        return list(self._users.values())