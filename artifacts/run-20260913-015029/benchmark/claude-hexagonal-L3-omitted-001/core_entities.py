"""Core domain entities for the user registration feature.

This module contains the pure business objects (Entities / Value Objects)
that have no knowledge of ports or adapters. They encapsulate invariants
of the domain itself.
"""

import re
from dataclasses import dataclass, field
import uuid


class InvalidUserDataError(Exception):
    """Raised when user data violates domain invariants."""


@dataclass
class User:
    """Represents a registered user of the system.

    This is a core domain entity: it knows how to validate itself but
    has no dependency on infrastructure, persistence or frameworks.
    """

    username: str
    email: str
    user_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __post_init__(self):
        if not self.username or len(self.username.strip()) < 3:
            raise InvalidUserDataError(
                "Username must be at least 3 characters long."
            )
        if not self.EMAIL_REGEX.match(self.email or ""):
            raise InvalidUserDataError(f"Invalid email address: {self.email}")

    def __str__(self):
        return f"User(id={self.user_id}, username={self.username}, email={self.email})"