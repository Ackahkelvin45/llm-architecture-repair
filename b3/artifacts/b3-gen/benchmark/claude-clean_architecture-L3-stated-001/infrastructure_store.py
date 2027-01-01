from domain_repository import UserRepository
from domain_entity import User


class InMemoryUserRepository(UserRepository):
    """Concrete adapter implementing the UserRepository port using an
    in-process dictionary, standing in for a real external database
    integration.

    properties: external
    """

    def __init__(self):
        self._users = {}

    def save(self, user: User) -> None:
        self._users[user.username] = user

    def find_by_username(self, username: str):
        return self._users.get(username)


class SequentialIdGenerator:
    """Infrastructure helper producing sequential identifiers for new users.

    properties: none
    """

    def __init__(self):
        self._counter = 0

    def next_id(self) -> str:
        self._counter += 1
        return f"user-{self._counter}"