"""Infrastructure layer: in-memory adapter for the UserRepository port.

This module implements the domain's persistence abstraction using plain
Python data structures. It may import domain, but the domain never
imports it.
"""

from typing import Dict, Optional

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of the UserRepository port."""

    def __init__(self) -> None:
        self._by_id: Dict[str, User] = {}
        self._by_email: Dict[str, str] = {}

    def save(self, user: User) -> None:
        self._by_id[user.user_id] = user
        self._by_email[user.email] = user.user_id

    def find_by_email(self, email: str) -> Optional[User]:
        user_id = self._by_email.get(email.lower())
        if user_id is None:
            return None
        return self._by_id.get(user_id)

    def find_by_id(self, user_id: str) -> Optional[User]:
        return self._by_id.get(user_id)