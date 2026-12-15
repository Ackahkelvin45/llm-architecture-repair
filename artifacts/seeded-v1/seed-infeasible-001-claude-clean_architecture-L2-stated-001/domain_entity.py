"""Domain entities and domain-level exceptions for the user registration feature."""


class DomainError(Exception):
    """Base class for all domain errors."""


class UserAlreadyExistsError(DomainError):
    """Raised when attempting to register a user that already exists."""


class InvalidUserDataError(DomainError):
    """Raised when user data violates a domain invariant."""


class User:
    """Represents a registered user within the domain model.

    properties: entity
    """

    def __init__(self, user_id: str, email: str, username: str):
        if not email or "@" not in email:
            raise InvalidUserDataError("Invalid email address")
        if not username:
            raise InvalidUserDataError("Username must not be empty")
        self.user_id = user_id
        self.email = email
        self.username = username

    def __repr__(self):
        return f"User(id={self.user_id}, email={self.email}, username={self.username})"