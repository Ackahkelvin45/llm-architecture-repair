"""Infrastructure layer: concrete persistence adapter.

Implements the UserRepositoryPort using a simple in-memory dictionary,
simulating what a database-backed repository would do.
"""

from typing import Optional, Dict

from domain_entity import User, Email, DuplicateUserError
from application_ports import UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """In-memory implementation of the user repository port."""

    def __init__(self):
        self._by_id: Dict[str, User] = {}
        self._by_email: Dict[str, User] = {}
        self._by_username: Dict[str, User] = {}

    def save(self, user: User) -> None:
        """Store the user, raising if the id already exists."""
        if user.user_id in self._by_id:
            raise DuplicateUserError(f"User id already exists: {user.user_id}")
        self._by_id[user.user_id] = user
        self._by_email[user.email.address] = user
        self._by_username[user.username] = user

    def find_by_email(self, email: Email) -> Optional[User]:
        """Look up a user by email address."""
        return self._by_email.get(email.address)

    def find_by_username(self, username: str) -> Optional[User]:
        """Look up a user by username."""
        return self._by_username.get(username)