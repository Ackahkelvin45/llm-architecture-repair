"""Domain layer: core business entities and value objects (Hexagonal core)."""

import re
from dataclasses import dataclass, field
from datetime import datetime


class DomainError(Exception):
    """Raised when a domain invariant is violated."""


@dataclass(frozen=True)
class Email:
    """Value object representing a validated email address."""

    value: str

    def __post_init__(self):
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        if not re.match(pattern, self.value):
            raise DomainError(f"Invalid email format: {self.value}")


@dataclass
class User:
    """Core domain entity representing a registered user.

    This is a plain object with no knowledge of persistence or delivery
    mechanisms -- it only enforces domain invariants.
    """

    user_id: str
    username: str
    email: Email
    created_at: datetime = field(default_factory=datetime.utcnow)
    active: bool = True

    def deactivate(self) -> None:
        """Deactivate the user account."""
        self.active = False

    def __str__(self) -> str:
        return f"User(id={self.user_id}, username={self.username}, email={self.email.value})"