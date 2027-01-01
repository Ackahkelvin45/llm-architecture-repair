"""Infrastructure layer: concrete persistence implementation.

Provides an in-memory implementation of the UserRepositoryInterface port
defined in the application layer. In a real system this could be swapped
for a SQL/NoSQL-backed repository without touching application or domain
code.
"""

from application_service import UserRepositoryInterface
from domain_entity import User


class InMemoryUserRepository(UserRepositoryInterface):
    """A simple dictionary-backed repository used for demo/testing purposes.

    Implements the persistence port required by RegistrationService using
    plain Python data structures instead of a real database.
    """

    def __init__(self):
        self._by_email = {}
        self._by_id = {}

    def find_by_email(self, email: str):
        """Look up a stored user by (case-insensitive) email address."""
        return self._by_email.get(email.lower())

    def save(self, user: User) -> None:
        """Store the user, indexed both by id and by email."""
        self._by_email[user.email] = user
        self._by_id[user.id] = user

    def count(self) -> int:
        """Return how many users are currently stored (helper for demos)."""
        return len(self._by_id)