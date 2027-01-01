"""Infrastructure layer: in-memory persistence implementation for users."""

from typing import Dict, Optional

from domain_entity import User, UserRepository


class InMemoryUserRepository(UserRepository):
    """Concrete UserRepository backed by an in-process dictionary.

    Stands in for a real database adapter (e.g. SQL, NoSQL) while still
    honouring the UserRepository contract declared in the domain layer.
    """

    def __init__(self):
        self._users_by_username: Dict[str, User] = {}
        self._next_id = 1

    def get_by_username(self, username: str) -> Optional[User]:
        return self._users_by_username.get(username)

    def save(self, user: User) -> None:
        self._users_by_username[user.username] = user

    def next_identity(self) -> int:
        identity = self._next_id
        self._next_id += 1
        return identity