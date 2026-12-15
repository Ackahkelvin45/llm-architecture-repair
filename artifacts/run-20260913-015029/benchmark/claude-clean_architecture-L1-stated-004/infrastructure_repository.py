"""Infrastructure layer: concrete repository implementation.

Provides an in-memory implementation of the domain's UserRepository
port. Depends on the domain layer only (implementing its abstraction).
"""

from typing import Dict

from domain_entity import User, Email
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """A simple dictionary-backed implementation of ``UserRepository``.

    Suitable for tests and demos; data is lost when the process ends.
    """

    def __init__(self):
        self._store: Dict[str, User] = {}

    def add(self, user: User) -> None:
        self._store[user.email.address] = user

    def exists_by_email(self, email: Email) -> bool:
        return email.address in self._store

    def get_by_email(self, email: Email) -> User:
        try:
            return self._store[email.address]
        except KeyError as exc:
            raise KeyError(f"No user found with email '{email}'") from exc