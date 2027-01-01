"""Adapter module: concrete secondary adapter implementing the repository port."""

from core_domain import User
from ports_repository import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """In-memory implementation of the user repository port.

    Suitable for tests and demos; stores users in a plain dictionary keyed
    by username.
    """

    def __init__(self) -> None:
        self._storage: dict[str, User] = {}

    def find_by_username(self, username: str):
        """Return the stored User object for username, or None if absent."""
        return self._storage.get(username)

    def save(self, user_id: str, username: str, email: str) -> None:
        """Persist the user into the in-memory dictionary."""
        self._storage[username] = User(user_id=user_id, username=username, email=email)