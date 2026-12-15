"""Infrastructure layer: concrete implementations of domain ports.

Provides an in-memory persistence mechanism implementing the
UserRepository contract defined in the domain layer. In a real system
this would be replaced by a database-backed implementation without any
change to the application or domain layers.
"""

from typing import Dict, Optional

from domain_entity import User, UserRepository


class InMemoryUserRepository(UserRepository):
    """Simple in-memory storage for User entities, useful for tests and
    demonstrations, implementing the UserRepository port."""

    def __init__(self):
        self._by_id: Dict[str, User] = {}
        self._by_username: Dict[str, str] = {}
        self._by_email: Dict[str, str] = {}

    def save(self, user: User) -> None:
        """Store the user, indexing it by id, username and email."""
        self._by_id[user.user_id] = user
        self._by_username[user.username.lower()] = user.user_id
        self._by_email[str(user.email).lower()] = user.user_id

    def get_by_username(self, username: str) -> Optional[User]:
        user_id = self._by_username.get(username.lower())
        return self._by_id.get(user_id) if user_id else None

    def get_by_email(self, email: str) -> Optional[User]:
        user_id = self._by_email.get(email.lower())
        return self._by_id.get(user_id) if user_id else None