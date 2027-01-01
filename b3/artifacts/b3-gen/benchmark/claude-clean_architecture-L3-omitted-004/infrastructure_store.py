"""Infrastructure layer: in-memory implementation of the UserRepository port."""

from domain_repository import UserRepository
from domain_entity import User


class InMemoryUserRepository(UserRepository):
    """A simple in-memory storage adapter for User entities.

    This stands in for a real database (SQL, NoSQL, etc.) and demonstrates
    how infrastructure can satisfy the domain-defined repository contract.
    """

    def __init__(self):
        self._users_by_username = {}
        self._next_id = 1

    def add(self, user: User) -> None:
        """Store the user keyed by username."""
        self._users_by_username[user.username] = user

    def get_by_username(self, username: str):
        """Return the stored user or None if absent."""
        return self._users_by_username.get(username)

    def exists(self, username: str) -> bool:
        """Return True if username is already registered."""
        return username in self._users_by_username

    def next_identity(self) -> int:
        """Generate the next sequential user id."""
        current = self._next_id
        self._next_id += 1
        return current