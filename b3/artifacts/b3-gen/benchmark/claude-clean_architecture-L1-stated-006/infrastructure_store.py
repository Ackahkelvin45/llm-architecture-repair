"""Infrastructure layer: concrete persistence implementation.

Implements the domain's UserRepository port using an in-memory store.
May depend on the domain layer but nothing above it.
"""

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """In-memory implementation of UserRepository, useful for tests/demo."""

    def __init__(self):
        self._users_by_id = {}
        self._usernames = set()
        self._emails = set()
        self._id_counter = 0

    def add(self, user: User) -> None:
        """Store the user and index its unique fields."""
        self._users_by_id[user.user_id] = user
        self._usernames.add(user.username.value)
        self._emails.add(user.email.value)

    def exists_with_username(self, username: str) -> bool:
        """Check username uniqueness in the in-memory index."""
        return username in self._usernames

    def exists_with_email(self, email: str) -> bool:
        """Check email uniqueness in the in-memory index."""
        return email in self._emails

    def next_id(self) -> int:
        """Increment and return the next sequential id."""
        self._id_counter += 1
        return self._id_counter

    def get_by_id(self, user_id: int):
        """Return a stored user by id, or None if absent."""
        return self._users_by_id.get(user_id)