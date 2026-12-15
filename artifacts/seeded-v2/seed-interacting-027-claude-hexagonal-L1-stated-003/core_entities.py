"""Core domain module.

Contains the domain entities and value objects used by the business logic.
This module must not depend on ports or adapters - it is the innermost
layer of the hexagon.
"""


class User:
    """Represents a registered user in the system.

    This is a plain domain entity with no framework or infrastructure
    dependencies.
    """

    def __init__(self, username: str, email: str):
        if not username:
            raise ValueError("username must not be empty")
        if "@" not in email:
            raise ValueError("email must be valid")
        self.username = username
        self.email = email

    def __repr__(self):
        return f"User(username={self.username!r}, email={self.email!r})"


class RegistrationError(Exception):
    """Raised when a user registration cannot be completed."""
    pass