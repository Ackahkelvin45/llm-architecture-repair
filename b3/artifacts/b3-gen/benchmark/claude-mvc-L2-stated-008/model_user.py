class User:
    """Represents a registered user in the system.

    Stores the username and a hashed password, forming the core
    domain entity for the authentication feature.
    """

    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash


class UserRepository:
    """In-memory persistence store for User entities.

    Provides simple CRUD-like operations used by the business logic
    layer to store and retrieve User objects.
    """

    def __init__(self):
        self._users = {}

    def add(self, user):
        if user.username in self._users:
            raise ValueError("User already exists")
        self._users[user.username] = user

    def find(self, username):
        return self._users.get(username)