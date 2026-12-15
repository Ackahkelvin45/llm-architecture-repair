"""Domain layer entities for the user registration feature."""

from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    """Represents a registered user within the domain model.

    properties: entity
    """
    user_id: str
    username: str
    email: str


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a user that already exists.

    properties: domain_error
    """
    pass


class InvalidRegistrationDataError(Exception):
    """Raised when registration input data fails domain validation rules.

    properties: domain_error
    """
    pass