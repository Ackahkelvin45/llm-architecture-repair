class User:
    """
    Represents a registered user in the system.

    properties: username
    properties: password_hash
    """
    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash


class UserRepository:
    """
    In-memory storage responsible for persisting and retrieving User
    entities. Acts as the data-access piece of the model layer.
    """
    def __init__(self):
        self._users = {}

    def add(self, user):
        self._users[user.username] = user

    def get(self, username):
        return self._users.get(username)

    def exists(self, username):
        return username in self._users