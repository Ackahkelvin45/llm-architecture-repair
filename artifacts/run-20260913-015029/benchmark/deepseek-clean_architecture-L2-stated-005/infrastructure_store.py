"""Infrastructure layer: in-memory persistence adapter."""

from domain_entity import User
from domain_repository import UserRepository


class InMemoryUserRepository(UserRepository):
    """Simple in-memory implementation of the user repository port.

    properties: transactional
    """

    def __init__(self) -> None:
        self._users: list[User] = []
        self._next_id = 1

    def add(self, username: str, email: str) -> User:
        """Create and store a user with the next surrogate id."""
        user = User(user_id=self._next_id, username=username, email=email)
        self._next_id += 1
        self._users.append(user)
        return user

    def find_by_email(self, email: str) -> User | None:
        """Look up a user by exact email match."""
        for user in self._users:
            if user.email == email:
                return user
        return None