"""Adapter implementing the user repository port with in-memory storage.

Adapters are allowed to depend on both ports (to implement them) and
core (to work with domain entities), but core and ports never depend
back on adapters.
"""

from ports_repository import UserRepositoryPort
from core_domain import User


class InMemoryUserRepository(UserRepositoryPort):
    """A simple in-memory implementation of the UserRepositoryPort.

    Suitable for tests or demos; stores users in a plain dict keyed by
    username, and tracks a monotonically increasing id counter.
    """

    def __init__(self):
        self._users_by_username = {}
        self._counter = 0

    def get_by_username(self, username: str):
        return self._users_by_username.get(username)

    def save(self, user: User) -> None:
        self._users_by_username[user.username] = user

    def next_id(self) -> int:
        self._counter += 1
        return self._counter