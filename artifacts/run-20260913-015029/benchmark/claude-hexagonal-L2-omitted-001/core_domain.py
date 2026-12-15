"""Domain layer: core business entities and value objects (framework-agnostic)."""

import re
from dataclasses import dataclass, field
from datetime import datetime


class DomainError(Exception):
    """Raised when a domain invariant is violated."""


@dataclass
class User:
    """Domain entity representing a registered user.

    Encapsulates the invariants of a valid user account, independent of
    any persistence or delivery mechanism.
    """

    username: str
    email: str
    created_at: datetime = field(default_factory=datetime.utcnow)

    EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __post_init__(self):
        if not self.username or len(self.username) < 3:
            raise DomainError("Username must be at least 3 characters long.")
        if not self.EMAIL_RE.match(self.email):
            raise DomainError(f"Invalid email address: {self.email}")

    def summary(self) -> str:
        """Return a human readable summary of the user."""
        return f"User(username={self.username}, email={self.email})"