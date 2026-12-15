"""Model layer: User entity and repository (no dependencies on controller or view)."""


class User:
    """
    Represents a registered user in the system.

    properties: username
    """
    def __init__(self, username: str, password_hash: str):
        self.username = username
        self.password_hash = password_hash


class UserRepository:
    """
    In-memory storage and lookup for User entities.

    properties: users
    """
    def __init__(self):
        self._users = {}

    def add(self, user: User) -> None:
        self._users[user.username] = user

    def get_by_username(self, username: str):
        return self._users.get(username)

    def exists(self, username: str) -> bool:
        return username in self._users