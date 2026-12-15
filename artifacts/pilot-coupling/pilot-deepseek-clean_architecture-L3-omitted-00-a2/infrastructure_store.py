"""Infrastructure layer: in-memory user repository implementation."""

from typing import Dict, Optional

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of the user repository."""

    def __init__(self) -> None:
        self._users: Dict[str, User] = {}
        self._by_username: Dict[str, str] = {}
        self._by_email: Dict[str, str] = {}
        self._counter = 0

    def next_id(self) -> str:
        """Return a fresh identifier for a new user."""
        self._counter += 1
        return f"user-{self._counter}"

    def find_by_username(self, username: str) -> Optional[User]:
        """Retrieve a user by username, or None when absent."""
        user_id = self._by_username.get(username)
        return self._users.get(user_id) if user_id else None

    def find_by_email(self, email: str) -> Optional[User]:
        """Retrieve a user by email, or None when absent."""
        user_id = self._by_email.get(email)
        return self._users.get(user_id) if user_id else None

    def save(self, user: User) -> None:
        """Persist the given user."""
        self._users[user.user_id] = user
        self._by_username[user.username] = user.user_id
        self._by_email[user.email] = user.user_id