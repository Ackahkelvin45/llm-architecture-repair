"""Persistence adapter module.

Provides a concrete in-memory implementation of the UserRepositoryPort.
In a real system this would be replaced by a SQL, NoSQL, or other
storage-backed adapter without touching the core or ports.
"""

from typing import Dict, Optional
from core_domain import User
from ports_interfaces import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """A simple in-memory adapter implementing UserRepositoryPort."""

    def __init__(self):
        self._users: Dict[str, User] = {}

    def find_by_username(self, username: str) -> Optional[User]:
        return self._users.get(username)

    def save(self, user: User) -> None:
        self._users[user.username] = user