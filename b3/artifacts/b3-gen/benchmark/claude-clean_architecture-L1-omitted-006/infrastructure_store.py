"""Infrastructure layer: concrete persistence adapter for UserRepositoryPort.

Implements the domain-defined port using a simple in-memory store. Could be
swapped for a SQL/NoSQL implementation without touching domain or
application code.
"""

from typing import Optional, Dict

from domain_entity import User
from domain_repository import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """An in-memory implementation of the User repository port."""

    def __init__(self):
        self._by_id: Dict[str, User] = {}
        self._email_index: Dict[str, str] = {}
        self._username_index: Dict[str, str] = {}

    def find_by_email(self, email_value: str) -> Optional[User]:
        """Look up a User by normalized email value."""
        user_id = self._email_index.get(email_value.lower())
        return self._by_id.get(user_id) if user_id else None

    def find_by_username(self, username_value: str) -> Optional[User]:
        """Look up a User by username value."""
        user_id = self._username_index.get(username_value)
        return self._by_id.get(user_id) if user_id else None

    def save(self, user: User) -> None:
        """Store the given User and update lookup indexes."""
        self._by_id[user.user_id] = user
        self._email_index[user.email.value] = user.user_id
        self._username_index[user.username.value] = user.user_id