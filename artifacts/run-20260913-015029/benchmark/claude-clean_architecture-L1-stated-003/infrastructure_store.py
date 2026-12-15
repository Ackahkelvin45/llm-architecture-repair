"""Infrastructure layer: in-memory implementation of the UserRepository port."""

from typing import Dict, Optional

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """A volatile, dictionary-backed UserRepository suitable for tests/demo.

    Stores users keyed by email in process memory. Not persistent
    across restarts; intended as a stand-in for a real database.
    """

    def __init__(self) -> None:
        self._users_by_email: Dict[str, User] = {}
        self._counter: int = 0

    def find_by_email(self, email: str) -> Optional[User]:
        return self._users_by_email.get(email)

    def save(self, user: User) -> None:
        self._users_by_email[user.email.value] = user

    def next_identity(self) -> int:
        self._counter += 1
        return self._counter