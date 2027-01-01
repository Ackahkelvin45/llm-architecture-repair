"""Domain entities and exceptions for the user registration feature."""


class User:
    """Represents a registered user within the domain."""

    def __init__(self, username: str, email: str):
        self.username = username
        self.email = email

    def __repr__(self):
        return f"User(username={self.username!r}, email={self.email!r})"


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a user that already exists."""
    pass


class InvalidRegistrationDataError(Exception):
    """Raised when registration data fails domain validation rules."""
    pass