"""Domain model for the User entity and its in-memory repository."""


class User:
    """Represents a registered user in the system."""

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username}, email={self.email})"


class UserRepository:
    """In-memory storage and lookup for User entities."""

    def __init__(self):
        self._users = {}
        self._next_id = 1

    def add(self, username, email, password_hash):
        user = User(self._next_id, username, email, password_hash)
        self._users[user.user_id] = user
        self._next_id += 1
        return user

    def find_by_email(self, email):
        for user in self._users.values():
            if user.email == email:
                return user
        return None

    def find_by_id(self, user_id):
        return self._users.get(user_id)

    def all(self):
        return list(self._users.values())