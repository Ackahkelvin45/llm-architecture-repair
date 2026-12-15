"""Model layer: domain entity and in-memory persistence for users."""

import re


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

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email!r})"


class UserRepository:
    """In-memory storage and retrieval of User entities."""

    def __init__(self):
        self._users_by_id = {}
        self._users_by_username = {}
        self._users_by_email = {}
        self._next_id = 1

    def exists_username(self, username):
        """Check whether a username is already taken."""
        return username.lower() in self._users_by_username

    def exists_email(self, email):
        """Check whether an email is already registered."""
        return email.lower() in self._users_by_email

    def save(self, username, email, password_hash):
        """Persist a new user and return the created User instance."""
        user_id = self._next_id
        self._next_id += 1

        user = User(user_id, username, email, password_hash)
        self._users_by_id[user_id] = user
        self._users_by_username[username.lower()] = user
        self._users_by_email[email.lower()] = user
        return user

    def find_by_id(self, user_id):
        """Retrieve a user by its identifier, or None if not found."""
        return self._users_by_id.get(user_id)

    def find_by_username(self, username):
        """Retrieve a user by username, or None if not found."""
        return self._users_by_username.get(username.lower())


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email):
    """Utility function to validate email format at the model level."""
    return bool(EMAIL_PATTERN.match(email))