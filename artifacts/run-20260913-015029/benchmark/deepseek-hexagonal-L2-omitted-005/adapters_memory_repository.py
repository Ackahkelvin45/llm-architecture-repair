"""In-memory adapter implementing the UserRepository port."""

from typing import Dict, List, Optional

from core_models import User
from ports_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of the user repository port."""

    def __init__(self) -> None:
        self._users: Dict[str, User] = {}
        self._counter = 0

    def save(self, user: User) -> User:
        """Store the user keyed by email and return it."""
        self._users[user.email] = user
        return user

    def find_by_email(self, email: str) -> Optional[User]:
        """Look up a user by their email address."""
        return self._users.get(email)

    def next_id(self) -> int:
        """Increment and return the internal identifier counter."""
        self._counter += 1
        return self._counter

    def all_users(self) -> List[User]:
        """Return all stored users (adapter-specific helper)."""
        return list(self._users.values())