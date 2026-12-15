"""Persistence adapter module.

Provides a concrete implementation of the UserRepositoryPort using an
in-memory dictionary, simulating a database for demonstration purposes.
"""

from ports_output import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """Driven adapter implementing UserRepositoryPort with in-memory storage."""

    def __init__(self):
        self._users = {}

    def find_by_username(self, username: str):
        return self._users.get(username)

    def save(self, user):
        self._users[user.username] = user
        return user