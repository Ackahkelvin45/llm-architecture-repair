"""Adapters layer: driven adapter providing in-memory persistence.

Implements the UserRepositoryPort contract using a simple in-memory dict,
suitable for tests or demonstrations, but swappable for a real database.
"""

from typing import Dict, Optional

from core_domain import User
from ports_repository import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """In-memory implementation of UserRepositoryPort."""

    def __init__(self):
        self._store: Dict[str, User] = {}

    def save(self, user: User) -> None:
        self._store[user.username] = user

    def find_by_username(self, username: str) -> Optional[User]:
        return self._store.get(username)

    def exists(self, username: str) -> bool:
        return username in self._store