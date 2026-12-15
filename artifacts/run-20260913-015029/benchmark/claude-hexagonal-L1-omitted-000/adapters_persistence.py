"""Persistence adapter for the Hexagonal Architecture example.

Implements the UserRepositoryPort using a simple in-memory dictionary.
In a real system this could be swapped for a SQL or NoSQL adapter
without touching the core business logic.
"""

from typing import Optional, Dict
from core_domain import User
from ports_repository import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """A driven (secondary) adapter storing users in memory.

    Useful for tests and demos; satisfies the UserRepositoryPort contract.
    """

    def __init__(self):
        self._store: Dict[str, User] = {}

    def find_by_username(self, username: str) -> Optional[User]:
        return self._store.get(username)

    def save(self, user: User) -> None:
        self._store[user.username] = user