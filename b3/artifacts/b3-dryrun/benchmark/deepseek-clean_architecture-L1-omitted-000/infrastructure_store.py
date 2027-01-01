"""Infrastructure layer for user registration.

Provides an in-memory persistence implementation of the repository port
defined by the application layer.
"""

from __future__ import annotations

from typing import Dict

from application_service import RegistrationRepositoryPort
from domain_entity import User


class InMemoryUserStore(RegistrationRepositoryPort):
    """In-memory user store implementing the registration repository port."""

    def __init__(self) -> None:
        self._users_by_id: Dict[str, User] = {}
        self._ids_by_email: Dict[str, str] = {}

    def save(self, user: User) -> None:
        """Persist a user, replacing any existing record with the same id."""
        self._users_by_id[user.user_id] = user
        self._ids_by_email[user.email] = user.user_id

    def find_by_email(self, email: str) -> User | None:
        """Return the user registered under the given email, if any."""
        user_id = self._ids_by_email.get(email)
        if user_id is None:
            return None
        return self._users_by_id.get(user_id)

    def find_by_id(self, user_id: str) -> User | None:
        """Return the user with the given id, if any."""
        return self._users_by_id.get(user_id)