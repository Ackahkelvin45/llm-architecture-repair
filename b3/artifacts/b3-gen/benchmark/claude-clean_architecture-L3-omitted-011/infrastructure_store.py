"""Infrastructure layer: concrete persistence adapter.

Implements the UserRepository port defined in the application layer using
a simple in-memory dictionary. This module depends on application and
domain layers, but nothing depends on it except the composition root.
"""

from typing import Dict, Optional

from application_service import UserRepository
from domain_entity import Email, User


class InMemoryUserRepository(UserRepository):
    """A UserRepository implementation backed by a plain Python dict.

    Suitable for tests and demos; swap for a SQL/NoSQL adapter in
    production without touching the application or domain layers.
    """

    def __init__(self):
        self._users_by_email: Dict[str, User] = {}

    def get_by_email(self, email: Email) -> Optional[User]:
        """Return the stored user matching the email, or None."""
        return self._users_by_email.get(email.value)

    def add(self, user: User) -> None:
        """Store the user keyed by its normalized email address."""
        self._users_by_email[user.email.value] = user

    def count(self) -> int:
        """Return how many users are currently stored (helper for demos)."""
        return len(self._users_by_email)