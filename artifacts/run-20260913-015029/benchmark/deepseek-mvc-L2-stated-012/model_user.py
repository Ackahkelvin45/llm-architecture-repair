"""Model layer: domain entities and persistence abstraction.

This module is intentionally ignorant of both the view and controller layers.
"""


class User:
    """Represents a registered user of the system.

    properties: authenticated
    """

    def __init__(self, user_id: str, username: str, password_hash: str):
        self.user_id = user_id
        self.username = username
        self.password_hash = password_hash
        self.authenticated = False

    def verify_password(self, password_hash: str) -> bool:
        """Return True when the supplied hash matches the stored hash."""
        return self.password_hash == password_hash

    def mark_authenticated(self) -> None:
        """Flag this user as authenticated."""
        self.authenticated = True

    def mark_logged_out(self) -> None:
        """Clear the authentication flag for this user."""
        self.authenticated = False


class UserRepository:
    """In-memory store that manages User entities.

    properties: authenticated
    """

    def __init__(self):
        self._users: dict[str, User] = {}
        self._counter = 0

    def add(self, username: str, password_hash: str) -> User:
        """Create and store a new User, returning the persisted entity."""
        self._counter += 1
        user_id = f"user-{self._counter}"
        user = User(user_id, username, password_hash)
        self._users[user_id] = user
        return user

    def get_by_username(self, username: str) -> User | None:
        """Look up a user by their username."""
        for user in self._users.values():
            if user.username == username:
                return user
        return None

    def get(self, user_id: str) -> User | None:
        """Look up a user by their identifier."""
        return self._users.get(user_id)