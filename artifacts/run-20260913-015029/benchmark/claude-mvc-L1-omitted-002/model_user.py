"""Model layer: defines the User entity and an in-memory repository
for persisting users. This module represents the domain/data layer
of the MVC architecture."""


class User:
    """Represents a registered user in the system."""

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self):
        """Return a serializable representation of the user (no password)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }


class UserRepository:
    """In-memory storage for User objects, simulating a persistence layer."""

    def __init__(self):
        self._users = {}
        self._next_id = 1

    def add(self, username, email, password_hash):
        """Create and store a new User, returning the created instance."""
        user = User(self._next_id, username, email, password_hash)
        self._users[user.user_id] = user
        self._next_id += 1
        return user

    def find_by_username(self, username):
        """Return the User with the given username, or None."""
        for user in self._users.values():
            if user.username == username:
                return user
        return None

    def find_by_email(self, email):
        """Return the User with the given email, or None."""
        for user in self._users.values():
            if user.email == email:
                return user
        return None

    def all(self):
        """Return a list of all stored users."""
        return list(self._users.values())