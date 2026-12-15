"""Domain layer: core business entities and rules, no external dependencies."""

import re
from dataclasses import dataclass, field
from datetime import datetime


class DomainError(Exception):
    """Raised when a domain invariant is violated."""


@dataclass
class User:
    """Represents a registered user of the system.

    This entity encapsulates the invariants that must always hold true
    for a user, independent of how it is stored or presented.
    """

    user_id: str
    username: str
    email: str
    password_hash: str
    created_at: datetime = field(default_factory=datetime.utcnow)

    EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __post_init__(self):
        if not self.username or len(self.username) < 3:
            raise DomainError("Username must be at least 3 characters long.")
        if not self.EMAIL_PATTERN.match(self.email):
            raise DomainError(f"Invalid email address: {self.email}")
        if not self.password_hash:
            raise DomainError("Password hash cannot be empty.")

    def rename(self, new_username: str) -> None:
        """Change the username, enforcing domain rules."""
        if not new_username or len(new_username) < 3:
            raise DomainError("Username must be at least 3 characters long.")
        self.username = new_username