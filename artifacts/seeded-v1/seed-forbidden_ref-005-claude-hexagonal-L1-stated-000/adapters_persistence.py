"""Persistence adapter module.

Provides a concrete, in-memory implementation of UserRepositoryPort.
Adapters are allowed to depend on both ports and core.
"""

from typing import Dict, Optional

from ports_repository import UserRepositoryPort
from core_domain import User


class InMemoryUserRepository(UserRepositoryPort):
    """A simple in-memory repository adapter used for demos and tests.

    Implements the UserRepositoryPort contract using a plain dict
    as storage, avoiding any external database dependency.
    """

    def __init__(self):
        self._store: Dict[str, User] = {}

    def find_by_username(self, username: str) -> Optional[User]:
        """Look up a user by username in the in-memory store."""
        return self._store.get(username)

    def save(self, user: User) -> None:
        """Store the user keyed by username."""
        self._store[user.username] = user

    def all_users(self):
        """Return all currently stored users (helper for inspection)."""
        return list(self._store.values())