"""Stateful repository adapter module.

Implements the core-defined UserRepositoryInterface directly. Being a
stateful adapter, it must not import the ports layer at all; it only
depends on the interface declared in the core layer.
"""

from core_domain import User, UserRepositoryInterface


class InMemoryUserRepository(UserRepositoryInterface):
    """In-memory storage for users.

    Maintains internal state across calls, hence marked stateful.

    properties: stateful
    """

    def __init__(self):
        self._users = {}

    def add(self, user: User) -> None:
        self._users[user.email] = user

    def exists(self, email: str) -> bool:
        return email in self._users

    def find_by_email(self, email: str):
        return self._users.get(email)