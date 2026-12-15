"""Infrastructure layer: in-memory implementation of the UserRepository port."""

from domain_entity import User
from application_repository import UserRepository


class InMemoryUserStore(UserRepository):
    """Simple in-memory user repository used for the sample backend."""

    def __init__(self) -> None:
        self._users: dict[int, User] = {}
        self._by_email: dict[str, User] = {}
        self._next_id = 1

    def next_id(self) -> int:
        return self._next_id

    def find_by_email(self, email: str) -> User | None:
        return self._by_email.get(email)

    def save(self, user: User) -> User:
        self._users[user.user_id] = user
        self._by_email[user.email] = user
        if user.user_id >= self._next_id:
            self._next_id = user.user_id + 1
        return user

    def all_users(self) -> list[User]:
        """Convenience helper for diagnostics and tests."""
        return list(self._users.values())