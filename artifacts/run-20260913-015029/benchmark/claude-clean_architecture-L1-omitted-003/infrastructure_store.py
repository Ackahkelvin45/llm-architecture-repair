"""Infrastructure layer: concrete persistence implementation.

Implements the UserRepository contract defined in the domain layer
using a simple in-memory dictionary as the storage backend. This
module could be swapped for a SQL/NoSQL implementation without any
change required in the application or domain layers.
"""
from typing import Dict, Optional

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserStore(UserRepository):
    """In-memory implementation of the UserRepository interface.

    Suitable for tests and demos; data does not survive process restart.
    """

    def __init__(self):
        self._users_by_id: Dict[int, User] = {}
        self._users_by_email: Dict[str, User] = {}
        self._counter: int = 0

    def get_by_email(self, email: str) -> Optional[User]:
        return self._users_by_email.get(email)

    def save(self, user: User) -> User:
        self._users_by_id[user.user_id] = user
        self._users_by_email[str(user.email)] = user
        return user

    def next_id(self) -> int:
        self._counter += 1
        return self._counter