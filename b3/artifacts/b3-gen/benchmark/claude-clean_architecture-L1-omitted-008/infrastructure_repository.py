"""Infrastructure layer: concrete persistence implementation.

Implements the UserRepository port using an in-memory dictionary. In a
real system this module would be swapped for a SQL/NoSQL-backed
implementation without any changes required in the domain or
application layers.
"""

from typing import Dict, Optional

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """A simple in-memory store implementing the UserRepository port."""

    def __init__(self):
        self._users_by_username: Dict[str, User] = {}

    def add(self, user: User) -> None:
        """Store the user keyed by username."""
        self._users_by_username[user.username] = user

    def get_by_username(self, username: str) -> Optional[User]:
        """Fetch a user by username."""
        return self._users_by_username.get(username)

    def exists_by_username(self, username: str) -> bool:
        """Check username uniqueness."""
        return username in self._users_by_username