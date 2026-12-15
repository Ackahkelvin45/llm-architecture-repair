class User:
    """
    Represents a registered user in the system.

    properties: username
    """

    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(username={self.username!r})"


class UserRepository:
    """
    In-memory repository responsible for persisting and retrieving
    User entities. No knowledge of controllers or views lives here.
    """

    def __init__(self):
        self._users = {}

    def add(self, user):
        self._users[user.username] = user

    def get(self, username):
        return self._users.get(username)

    def exists(self, username):
        return username in self._users