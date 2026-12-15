"""Persistence adapter module.

Implements the UserRepositoryPort using a simple in-memory dictionary.
In a real system this could be replaced by a SQL/NoSQL adapter without
touching the core or the ports.
"""

from typing import Optional, Dict

from core_domain import User
from ports_registration import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """A simple in-memory implementation of the user repository port."""

    def __init__(self):
        self._users_by_email: Dict[str, User] = {}

    def find_by_email(self, email: str) -> Optional[User]:
        return self._users_by_email.get(email.strip().lower())

    def save(self, user: User) -> None:
        self._users_by_email[user.email] = user

    def all_users(self):
        """Return all stored users (helper for demonstration/testing)."""
        return list(self._users_by_email.values())