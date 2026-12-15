"""Adapters layer: driven adapter implementing UserRepositoryPort using
an in-memory dictionary. In production this could be swapped for a SQL,
NoSQL, or remote-service backed implementation without touching the core."""

from typing import Dict, Optional

from core_domain import User
from ports_repository import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """A simple in-memory implementation of the UserRepositoryPort."""

    def __init__(self):
        self._users: Dict[str, User] = {}

    def save(self, user: User) -> None:
        self._users[user.username] = user

    def find_by_username(self, username: str) -> Optional[User]:
        return self._users.get(username)