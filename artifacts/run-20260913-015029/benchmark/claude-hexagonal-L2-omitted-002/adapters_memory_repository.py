"""Adapters module: in-memory implementation of the UserRepositoryPort.

This is a 'driven' (secondary) adapter: the core calls into it through the
port interface, but it lives outside the core hexagon.
"""

from core_domain import User
from ports_user_repository import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """Simple dictionary-backed repository adapter for User entities.

    Suitable for tests or demos; a real system might swap this for a
    SQL or NoSQL adapter without changing the core service.
    """

    def __init__(self):
        self._users = {}

    def find_by_username(self, username: str) -> User:
        return self._users.get(username)

    def save(self, user: User) -> None:
        self._users[user.username] = user

    def list_all(self):
        return list(self._users.values())