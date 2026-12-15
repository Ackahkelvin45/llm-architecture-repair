"""Adapters layer: concrete outbound adapter for persistence.

This in-memory repository implements the UserRepositoryPort and could
be swapped for a SQL, NoSQL, or remote-service implementation without
touching the core business logic.
"""

from core_domain import User
from ports_repository import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """A simple in-memory adapter implementing UserRepositoryPort.

    Stores users in a dictionary keyed by user_id, simulating a real
    persistence mechanism for demonstration/testing purposes.
    """

    def __init__(self):
        self._users_by_id = {}

    def save(self, user: User) -> None:
        self._users_by_id[user.user_id] = user

    def find_by_email(self, email: str) -> User:
        normalized = email.strip().lower()
        for user in self._users_by_id.values():
            if user.email == normalized:
                return user
        return None

    def find_by_id(self, user_id: str) -> User:
        return self._users_by_id.get(user_id)

    def all_users(self):
        """Return all stored users (helper for inspection/tests)."""
        return list(self._users_by_id.values())