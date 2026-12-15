"""Adapter layer: in-memory implementation of the UserRepositoryPort.

This is a concrete "driven" adapter. It could be swapped for a SQL or NoSQL
implementation without touching the core business logic.
"""

from ports_repository import UserRepositoryPort
from core_domain import User


class InMemoryUserRepository(UserRepositoryPort):
    """Simple in-memory storage adapter implementing UserRepositoryPort.

    Useful for tests and demonstrations; stores users in a dict keyed by
    email.
    """

    def __init__(self):
        self._users_by_email = {}

    def save(self, user: User) -> None:
        self._users_by_email[user.email] = user

    def find_by_email(self, email: str) -> User:
        return self._users_by_email.get(email)

    def all_users(self):
        return self._users_by_email.values()