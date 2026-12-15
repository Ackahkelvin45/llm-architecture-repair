"""Domain layer for the Hexagonal Architecture example.

Contains the core business entities and domain-specific exceptions.
These objects have no knowledge of ports or adapters.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    """Represents a registered user in the system.

    This is a plain domain entity with no persistence or framework concerns.
    """
    username: str
    email: str

    def __post_init__(self):
        if not self.username or not self.username.strip():
            raise ValueError("username must not be empty")
        if "@" not in self.email:
            raise ValueError("email must contain '@'")


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a user that already exists."""

    def __init__(self, username: str):
        super().__init__(f"User '{username}' already exists")
        self.username = username


class InvalidUserDataError(Exception):
    """Raised when supplied user data fails domain validation."""
    pass