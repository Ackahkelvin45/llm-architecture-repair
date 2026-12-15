"""Domain layer: core business entities for the User Registration feature."""

import re
from dataclasses import dataclass, field
from datetime import datetime


class InvalidUserDataError(Exception):
    """Raised when user data does not satisfy domain invariants."""


@dataclass
class User:
    """Domain entity representing a registered user.

    Encapsulates the invariants that must hold for any User instance,
    independent of how it is persisted or delivered to clients.
    """

    username: str
    email: str
    created_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self):
        if not self.username or len(self.username) < 3:
            raise InvalidUserDataError("Username must be at least 3 characters long.")
        if not self._is_valid_email(self.email):
            raise InvalidUserDataError(f"Invalid email address: {self.email}")

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        return bool(re.match(pattern, email))