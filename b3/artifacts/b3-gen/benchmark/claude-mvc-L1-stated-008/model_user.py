"""Domain-level model objects for the user registration feature.

This module has no dependency on controller or view layers, in line with
the MVC architectural constraints.
"""


class UserValidationError(Exception):
    """Raised when user input fails domain validation rules."""
    pass


class User:
    """Represents a registered user entity.

    Holds only data and very small invariants related to the entity itself.
    """

    def __init__(self, username: str, email: str, password_hash: str):
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self) -> dict:
        """Return a plain dict representation safe for external exposure."""
        return {"username": self.username, "email": self.email}

    def __repr__(self) -> str:
        return f"User(username={self.username!r}, email={self.email!r})"