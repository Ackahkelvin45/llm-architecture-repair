"""Infrastructure layer: in-memory implementation of the UserRepository port."""

from __future__ import annotations

from typing import Dict, List, Optional

from domain_entity import User, UserRepository


class InMemoryUserStore(UserRepository):
    """Simple in-memory adapter satisfying the UserRepository contract."""

    def __init__(self) -> None:
        self._users: Dict[int, User] = {}
        self._next_id = 1

    def add(self, user: User) -> User:
        """Store a user, assigning a fresh identifier if needed."""
        stored = User(
            user_id=self._next_id,
            email=user.email,
            name=user.name,
            is_active=user.is_active,
        )
        self._users[stored.user_id] = stored
        self._next_id += 1
        return stored

    def find_by_email(self, email: str) -> Optional[User]:
        """Look a user up by email (exact match)."""
        for user in self._users.values():
            if user.email == email:
                return user
        return None

    def list_all(self) -> List[User]:
        """Return all users in insertion order."""
        return list(self._users.values())