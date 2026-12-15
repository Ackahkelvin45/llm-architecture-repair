"""Data transfer objects used by the presentation layer."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class RegisterUserRequest:
    """Incoming HTTP-like request payload for user registration."""

    username: str
    email: str
    password: str


@dataclass
class RegisterUserResponse:
    """Outgoing response payload for a user registration."""

    user_id: str
    username: str
    email: str
    error: Optional[str] = None