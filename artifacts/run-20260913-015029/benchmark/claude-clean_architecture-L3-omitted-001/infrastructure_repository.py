"""Infrastructure layer: in-memory implementation of the UserRepository port."""

from typing import Dict, Optional

from domain_entity import User
from domain_ports import UserRepository


class InMemoryUserRepository(UserRepository):
    """A simple in-memory user repository for demonstration and testing.

    In a real system this would be replaced by an implementation backed
    by SQL, NoSQL, or another persistence technology, without any
    change required in the application or domain layers.
    """

    def __init__(self):
        self._users_by_email: Dict[str, User] = {}

    def exists_by_email(self, email: str) -> bool:
        return email in self._users_by_email

    def add(self, user: User) -> None:
        self._users_by_email[user.email] = user

    def get_by_email(self, email: str) -> Optional[User]:
        return self._users_by_email.get(email)