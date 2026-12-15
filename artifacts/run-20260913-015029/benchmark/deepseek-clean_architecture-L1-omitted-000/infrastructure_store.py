"""Infrastructure layer: an in-memory adapter implementing the domain port."""
from typing import Optional

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of the UserRepository port.

    Useful for tests and local development; swap it for a SQL-backed
    adapter without touching the application or domain layers.
    """

    def __init__(self) -> None:
        self._users: dict = {}

    def add(self, user: User) -> None:
        """Persist a new user in the internal dictionary."""
        self._users[user.user_id] = user

    def get_by_id(self, user_id: str) -> Optional[User]:
        """Look up a user by identifier."""
        return self._users.get(user_id)

    def get_by_email(self, email: str) -> Optional[User]:
        """Look up a user by normalised email address."""
        normalised = email.strip().lower()
        for user in self._users.values():
            if user.email == normalised:
                return user
        return None

    def list_all(self) -> list:
        """Return every stored user as a list."""
        return list(self._users.values())