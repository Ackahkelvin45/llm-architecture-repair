"""Domain entity module for the User Registration feature.

This module MUST NOT import controller or view modules.
"""


class User:
    """Represents a registered user in the system.

    Encapsulates the core domain data and basic invariants for a user.
    """

    def __init__(self, username: str, email: str, password_hash: str):
        if not username or not isinstance(username, str):
            raise ValueError("username must be a non-empty string")
        if not email or "@" not in email:
            raise ValueError("email must be a valid-looking address")
        if not password_hash:
            raise ValueError("password_hash must not be empty")

        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self) -> dict:
        """Return a plain-dict representation of the user (no secrets exposed)."""
        return {"username": self.username, "email": self.email}

    def __repr__(self):
        return f"User(username={self.username!r}, email={self.email!r})"