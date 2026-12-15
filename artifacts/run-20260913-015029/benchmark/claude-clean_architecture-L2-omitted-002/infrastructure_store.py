"""Infrastructure layer: concrete implementations of application ports.

Provides an in-memory persistence mechanism satisfying the
UserRepository contract defined in the application layer. Could be
swapped for a SQL/NoSQL implementation without touching the
application or domain layers.
"""

from typing import Dict, Optional

from domain_entity import User
from application_service import UserRepository


class InMemoryUserRepository(UserRepository):
    """A minimal in-memory store for User entities, keyed by email.

    Intended as a stand-in for a real database in tests or demos.
    """

    def __init__(self):
        self._by_email: Dict[str, User] = {}
        self._by_id: Dict[str, User] = {}

    def get_by_email(self, email: str) -> Optional[User]:
        return self._by_email.get(email)

    def get_by_id(self, user_id: str) -> Optional[User]:
        """Extra convenience lookup, not part of the port but useful
        for infrastructure-level querying (e.g. admin tooling).
        """
        return self._by_id.get(user_id)

    def save(self, user: User) -> None:
        self._by_email[str(user.email)] = user
        self._by_id[user.user_id] = user

    def count(self) -> int:
        """Return the number of stored users."""
        return len(self._by_id)