"""Domain model entities for the user registration feature."""

import re


class User:
    """Represents a registered user in the domain model."""

    def __init__(self, user_id, username, email, password_hash):
        """Initialise a user entity with validated core attributes."""
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self):
        """Return a serialisable representation of the user."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }


class UserFactory:
    """Creates and validates user entities from raw input data."""

    USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,20}$")
    EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    @staticmethod
    def validate_username(username):
        """Return True if the username matches the required format."""
        return bool(username) and bool(UserFactory.USERNAME_RE.match(username))

    @staticmethod
    def validate_email(email):
        """Return True if the email matches the required format."""
        return bool(email) and bool(UserFactory.EMAIL_RE.match(email))

    @staticmethod
    def make_user(user_id, username, email, password_hash):
        """Build a User entity after basic attribute validation."""
        if not UserFactory.validate_username(username):
            raise ValueError("Invalid username")
        if not UserFactory.validate_email(email):
            raise ValueError("Invalid email")
        return User(user_id, username, email, password_hash)