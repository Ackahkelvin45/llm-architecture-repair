"""Domain entities for the user registration feature."""

import re


class UserValidationError(Exception):
    """Raised when user data fails validation rules."""
    pass


class User:
    """Represents a registered user in the system.

    This is a plain domain entity holding user attributes only;
    it contains no persistence or business-rule logic itself.
    """

    _EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @classmethod
    def is_valid_email(cls, email):
        """Return True if the given email has a plausible format."""
        return bool(cls._EMAIL_PATTERN.match(email))

    def to_dict(self):
        """Return a serializable dict representation (no password)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }

    def __repr__(self):
        return f"User(user_id={self.user_id!r}, username={self.username!r})"