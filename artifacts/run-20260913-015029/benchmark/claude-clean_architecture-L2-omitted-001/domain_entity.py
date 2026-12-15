"""Domain layer: core business entities and rules.

This module has no dependencies on other layers (application,
infrastructure, presentation). It only models the business concepts.
"""

import re
from dataclasses import dataclass, field
from datetime import datetime


class DomainError(Exception):
    """Raised when a domain invariant is violated."""
    pass


@dataclass
class User:
    """Represents a registered user of the system.

    A User is a core domain entity. It enforces its own invariants
    (valid email format, non-empty username) independently of how it
    is persisted or exposed to the outside world.
    """

    user_id: str
    username: str
    email: str
    created_at: datetime = field(default_factory=datetime.utcnow)

    _EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __post_init__(self):
        if not self.username or not self.username.strip():
            raise DomainError("Username must not be empty.")
        if not self._EMAIL_RE.match(self.email):
            raise DomainError(f"Invalid email address: {self.email}")

    def rename(self, new_username: str) -> None:
        """Change the username, enforcing the non-empty invariant."""
        if not new_username or not new_username.strip():
            raise DomainError("Username must not be empty.")
        self.username = new_username