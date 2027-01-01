"""In-memory persistence module for User aggregates (model layer)."""


class UserRepository:
    """Stores and retrieves User entities.

    properties: size
    """

    def __init__(self):
        self._users = {}

    def add(self, user):
        self._users[user.username] = user

    def get(self, username):
        return self._users.get(username)

    def exists(self, username):
        return username in self._users

    @property
    def size(self):
        return len(self._users)