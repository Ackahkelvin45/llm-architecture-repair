"""Adapters module: in-memory persistence.

Implements the UserRepositoryPort using a simple in-memory dictionary.
This is a driven (secondary) adapter that plugs into the core through
the port abstraction defined in ports_repository.
"""

from typing import Dict, List, Optional

from core_domain import User
from ports_repository import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """A volatile, in-memory implementation of the user repository port.

    Useful for testing and demonstration purposes; data is lost when the
    process terminates.
    """

    def __init__(self) -> None:
        self._users: Dict[str, User] = {}

    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user with the given email, if present."""
        return self._users.get(email)

    def save(self, user: User) -> None:
        """Store the user keyed by their email address."""
        self._users[user.email] = user

    def list_all(self) -> List[User]:
        """Return a list snapshot of all stored users."""
        return list(self._users.values())