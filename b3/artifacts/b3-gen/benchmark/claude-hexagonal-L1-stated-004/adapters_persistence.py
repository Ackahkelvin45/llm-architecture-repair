"""Driven adapter implementing UserRepositoryPort using in-memory storage."""

from ports_repository import UserRepositoryPort
from core_domain import User


class InMemoryUserRepository(UserRepositoryPort):
    """Stores users in a process-local dictionary; useful for tests/demo."""

    def __init__(self):
        self._users = {}

    def find_by_username(self, username: str):
        return self._users.get(username)

    def save(self, user: User):
        self._users[user.username] = user