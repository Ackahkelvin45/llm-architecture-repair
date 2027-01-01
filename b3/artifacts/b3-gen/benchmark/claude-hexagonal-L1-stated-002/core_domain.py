"""Domain layer: core entities and domain-specific exceptions.

This module has no dependencies on ports or adapters, as required by the
hexagonal architecture rules (core must not import adapters).
"""


class User:
    """Represents a registered user within the system.

    This is a plain domain entity: it only carries data and minimal
    invariants, no infrastructure concerns.
    """

    def __init__(self, user_id: int, username: str, email: str):
        if not username:
            raise ValueError("username must not be empty")
        if "@" not in email:
            raise ValueError("email must be valid")
        self.user_id = user_id
        self.username = username
        self.email = email

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email!r})"


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that already exists."""

    def __init__(self, username: str):
        super().__init__(f"User with username '{username}' already exists")
        self.username = username