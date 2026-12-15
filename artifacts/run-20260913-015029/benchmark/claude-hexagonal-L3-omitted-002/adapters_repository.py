"""Infrastructure adapter implementing the UserRepositoryPort in-memory.

This is a driven (secondary) adapter: the core calls into it through
the port interface, but it has no knowledge of the core's business logic.
"""

from ports_repository import UserRepositoryPort
from core_domain import User


class InMemoryUserRepository(UserRepositoryPort):
    """Simple in-memory implementation of the user repository port.

    Suitable for testing or lightweight deployments without a real
    database.
    """

    def __init__(self):
        self._users_by_id = {}
        self._users_by_email = {}

    def save(self, user: User) -> None:
        self._users_by_id[user.user_id] = user
        self._users_by_email[user.email] = user

    def find_by_email(self, email: str) -> User:
        return self._users_by_email.get(email.strip().lower())

    def find_by_id(self, user_id: str) -> User:
        return self._users_by_id.get(user_id)