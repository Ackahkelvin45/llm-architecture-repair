"""Infrastructure layer: concrete persistence adapter.

Implements the domain repository interface using an in-memory dictionary,
simulating a database backend without third-party dependencies.
"""

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """Simple in-memory implementation of UserRepository for demo/testing."""

    def __init__(self):
        self._users_by_username = {}

    def add(self, user: User) -> None:
        """Store the user keyed by its username."""
        self._users_by_username[user.username] = user

    def get_by_username(self, username: str) -> User:
        """Return the stored user or raise LookupError if not found."""
        try:
            return self._users_by_username[username]
        except KeyError:
            raise LookupError(f"No user found with username: {username}")

    def exists(self, username: str) -> bool:
        """Return True if the username is already registered."""
        return username in self._users_by_username