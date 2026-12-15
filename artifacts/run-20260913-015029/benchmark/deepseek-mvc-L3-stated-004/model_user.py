"""User domain model for the authentication feature.

properties: authenticated
"""


class User:
    """Represents an application user account.

    properties: authenticated
    """

    def __init__(self, username: str, password_hash: str) -> None:
        self.username = username
        self.password_hash = password_hash
        self.authenticated = False

    def verify_password(self, password_hash: str) -> bool:
        """Return True when the supplied hash matches the stored hash."""
        return self.password_hash == password_hash

    def mark_authenticated(self) -> None:
        """Set the authenticated flag on the user."""
        self.authenticated = True

    def mark_unauthenticated(self) -> None:
        """Clear the authenticated flag on the user."""
        self.authenticated = False


class UserRepository:
    """In-memory store of user records."""

    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def add(self, user: User) -> None:
        """Store a user record."""
        self._users[user.username] = user

    def find(self, username: str) -> User | None:
        """Look up a user by username."""
        return self._users.get(username)