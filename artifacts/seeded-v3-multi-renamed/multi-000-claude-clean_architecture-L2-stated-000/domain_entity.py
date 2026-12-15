"""Domain entities for the user registration feature."""

from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    """Represents a registered user.

    properties: entity
    """
    user_id: str
    email: str
    display_name: str


class DuplicateUserError(Exception):
    """Raised when attempting to register a user that already exists.

    properties: domain_error
    """
    pass