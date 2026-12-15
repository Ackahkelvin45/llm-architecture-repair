"""Infrastructure layer: concrete adapters for external concerns.

Implements the UserRepository port using an in-memory data store.
In a real system this could be swapped for a SQL/NoSQL adapter
without touching the application or domain layers.
"""

from typing import Dict, Optional

from application_service import UserRepository
from domain_entity import User


class InMemoryUserRepository(UserRepository):
    """In-memory implementation of the UserRepository port.

    Stores users in a plain dictionary keyed by email, suitable for
    tests and demos; not persistent across process restarts.
    """

    def __init__(self):
        self._users_by_email: Dict[str, User] = {}

    def find_by_email(self, email: str) -> Optional[User]:
        return self._users_by_email.get(email)

    def save(self, user: User) -> None:
        self._users_by_email[str(user.email)] = user

    def count(self) -> int:
        """Utility method: return number of stored users."""
        return len(self._users_by_email)