"""Infrastructure layer: concrete repository implementation.

Provides an in-memory implementation of the UserRepository port
defined in the domain layer. In a real system this could be swapped
for a SQL, NoSQL, or external service-backed implementation without
affecting the application or domain layers.
"""

import itertools
from typing import Dict, Optional

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """A simple in-memory store fulfilling the UserRepository contract."""

    def __init__(self):
        self._users_by_id: Dict[str, User] = {}
        self._id_counter = itertools.count(1)

    def get_by_email(self, email: str) -> Optional[User]:
        for user in self._users_by_id.values():
            if user.email == email:
                return user
        return None

    def save(self, user: User) -> None:
        self._users_by_id[user.user_id] = user

    def next_id(self) -> str:
        return str(next(self._id_counter))

    def all_users(self):
        """Return a list of all stored users (helper for inspection/tests)."""
        return list(self._users_by_id.values())