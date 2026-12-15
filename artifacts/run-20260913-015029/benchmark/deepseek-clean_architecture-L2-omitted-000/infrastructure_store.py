"""Infrastructure layer: in-memory repository implementation."""

from typing import Dict, Optional

from domain_entity import Email, User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """Simple in-memory storage adapter for User aggregates."""

    def __init__(self) -> None:
        self._by_email: Dict[str, User] = {}

    def find_by_email(self, email: Email) -> Optional[User]:
        return self._by_email.get(email.value)

    def save(self, user: User) -> User:
        self._by_email[user.email.value] = user
        return user