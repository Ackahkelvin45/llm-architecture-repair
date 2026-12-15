"""Driven adapter implementing the UserRepositoryPort using an
in-memory dictionary. Suitable for tests or lightweight demos.
"""

from typing import Dict, Optional
from core_entities import User
from ports_repository import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """A simple in-memory implementation of the user repository port.

    Stores users in a Python dict keyed by user_id, and provides
    lookup helpers by username and email.
    """

    def __init__(self):
        self._users: Dict[str, User] = {}

    def save(self, user: User) -> None:
        self._users[user.user_id] = user

    def find_by_username(self, username: str) -> Optional[User]:
        for user in self._users.values():
            if user.username == username:
                return user
        return None

    def find_by_email(self, email: str) -> Optional[User]:
        for user in self._users.values():
            if user.email == email:
                return user
        return None