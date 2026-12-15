"""Adapters layer: concrete infrastructure implementing the repository port."""

from typing import Dict, Optional

from core_domain import User
from ports_repository import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """A simple in-memory implementation of the UserRepositoryPort.

    Acts as a driven (secondary) adapter, plugging into the core service
    via the port interface. Could be swapped for a SQL or NoSQL adapter
    without changing any core business logic.
    """

    def __init__(self):
        self._by_id: Dict[str, User] = {}

    def save(self, user: User) -> None:
        self._by_id[user.user_id] = user

    def find_by_username(self, username: str) -> Optional[User]:
        for user in self._by_id.values():
            if user.username == username:
                return user
        return None

    def find_by_email(self, email: str) -> Optional[User]:
        for user in self._by_id.values():
            if user.email.value == email:
                return user
        return None

    def all_users(self):
        """Return all stored users (helper for demonstration/testing)."""
        return list(self._by_id.values())