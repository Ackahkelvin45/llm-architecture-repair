"""Persistence adapter module.

Implements the UserRepositoryPort using a simple in-memory dictionary.
Adapters are allowed to depend on both core and ports, since they sit
at the outer layer of the hexagon and plug into it.
"""

from core_entities import User
from ports_repository import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """A volatile, dictionary-backed implementation of UserRepositoryPort.

    Intended for tests and demos; data does not survive process restarts.
    """

    def __init__(self):
        self._users = {}

    def exists(self, username: str) -> bool:
        return username in self._users

    def add(self, user: User) -> None:
        self._users[user.username] = user

    def get(self, username: str):
        return self._users.get(username)