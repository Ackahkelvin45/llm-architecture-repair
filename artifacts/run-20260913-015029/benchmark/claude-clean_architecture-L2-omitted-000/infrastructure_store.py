"""Infrastructure layer: concrete adapters implementing application ports."""

from application_service import UserRepository
from domain_entity import User


class InMemoryUserRepository(UserRepository):
    """In-memory implementation of the UserRepository port.

    Stores users in a plain dictionary; suitable for tests or as a
    stand-in for a real database (e.g. SQL, NoSQL) adapter.
    """

    def __init__(self):
        self._users_by_email = {}
        self._users_by_id = {}

    def find_by_email(self, email: str):
        """Return the User with the given email, or None if absent."""
        return self._users_by_email.get(email)

    def save(self, user: User) -> None:
        """Store the user, indexed both by id and by email."""
        self._users_by_email[user.email] = user
        self._users_by_id[user.user_id] = user

    def all_users(self):
        """Return a list of all stored users (helper for inspection/testing)."""
        return list(self._users_by_id.values())