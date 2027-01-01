from dataclasses import dataclass


@dataclass
class User:
    """Domain entity representing a registered user.

    properties: none
    """
    user_id: str
    email: str
    password_hash: str


class UserAlreadyExistsError(Exception):
    """Domain error raised when a user with the same email already exists."""
    pass


class InvalidRegistrationError(Exception):
    """Domain error raised when registration input data is invalid."""
    pass