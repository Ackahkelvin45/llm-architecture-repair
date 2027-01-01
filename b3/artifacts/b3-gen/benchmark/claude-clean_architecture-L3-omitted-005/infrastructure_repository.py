"""Infrastructure layer: persistence adapter implementing the repository port.

Depends on the application layer (to satisfy its port contracts) and the
domain layer (to manipulate entities). This is where storage technology
details would normally live; here a simple in-memory store stands in for
a real database.
"""

from domain_entities import User, Email
from application_service import UserRepository


class InMemoryUserRepository(UserRepository):
    """A UserRepository implementation backed by an in-process dictionary.

    Suitable for tests and demos; swap for a SQL/NoSQL adapter in
    production without touching the application or domain layers.
    """

    def __init__(self):
        self._users_by_email = {}
        self._users_by_id = {}

    def find_by_email(self, email: Email):
        """Look up a stored user by email, returning None if absent."""
        return self._users_by_email.get(email.address)

    def save(self, user: User) -> User:
        """Store the user in both indexes and return it unchanged."""
        self._users_by_email[user.email.address] = user
        self._users_by_id[user.user_id] = user
        return user