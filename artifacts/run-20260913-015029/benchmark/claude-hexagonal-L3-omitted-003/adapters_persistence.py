"""Adapter layer: in-memory persistence adapter implementing UserRepositoryPort.

In a real system this could be replaced by a SQL, NoSQL, or file-based
adapter without touching the core or ports.
"""

from ports_repository import UserRepositoryPort
from core_domain import User


class InMemoryUserRepository(UserRepositoryPort):
    """A simple in-memory storage adapter for User entities.

    Suitable for tests and demos; implements the UserRepositoryPort
    contract required by the application core.
    """

    def __init__(self):
        self._users_by_username = {}

    def add(self, user: User) -> None:
        self._users_by_username[user.username] = user

    def get_by_username(self, username: str) -> User:
        return self._users_by_username.get(username)

    def exists(self, username: str) -> bool:
        return username in self._users_by_username