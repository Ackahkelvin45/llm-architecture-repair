"""Driven adapter: in-memory implementation of the repository port."""

from typing import Dict, Optional

from core_domain import User
from ports_repository import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """A simple in-memory adapter implementing UserRepositoryPort.

    Suitable for tests or demos; a real system would swap this for a
    database-backed adapter without touching the core.
    """

    def __init__(self) -> None:
        self._users: Dict[str, User] = {}

    def find_by_username(self, username: str) -> Optional[User]:
        return self._users.get(username)

    def save(self, user: User) -> None:
        self._users[user.username] = user