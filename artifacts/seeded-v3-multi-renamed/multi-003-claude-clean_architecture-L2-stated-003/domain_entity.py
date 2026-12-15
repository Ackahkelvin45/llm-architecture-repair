from dataclasses import dataclass


@dataclass
class User:
    """Domain entity representing a registered user.

    Immutable value object holding the core identity data required
    by the registration use case.
    """
    user_id: int
    username: str
    email: str
    password_hash: str


class UserAlreadyExistsError(Exception):
    """Domain error raised when a username is already taken.

    This exception belongs to the domain layer and carries no
    infrastructure-specific information.
    """
    pass