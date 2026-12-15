"""In-memory persistence adapter implementing the domain repository port."""

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """Simple in-memory implementation of UserRepository.

    properties: transactional
    """

    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def save(self, user: User) -> None:
        self._users[user.email] = user

    def find_by_email(self, email: str) -> User | None:
        return self._users.get(email)