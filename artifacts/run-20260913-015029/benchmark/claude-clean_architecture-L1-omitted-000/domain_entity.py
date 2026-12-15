"""Domain layer: core business entities and domain-level exceptions.

This module has no dependencies on any other layer. It represents the
innermost circle of Clean Architecture.
"""

import re
from dataclasses import dataclass, field
from datetime import datetime


class DomainError(Exception):
    """Base exception for all domain rule violations."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain rules."""


class WeakPasswordError(DomainError):
    """Raised when a password does not meet minimum security requirements."""


_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass
class User:
    """Represents a registered user of the system.

    This is a pure domain entity: it enforces its own invariants and knows
    nothing about databases, HTTP, or frameworks.
    """

    user_id: str
    email: str
    password_hash: str
    created_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if not _EMAIL_PATTERN.match(self.email):
            raise InvalidEmailError(f"'{self.email}' is not a valid email address")

    @staticmethod
    def validate_password_strength(raw_password: str) -> None:
        """Validate that a raw password meets domain security rules.

        Raises:
            WeakPasswordError: if the password is too weak.
        """
        if len(raw_password) < 8:
            raise WeakPasswordError("Password must be at least 8 characters long")
        if raw_password.lower() == raw_password:
            raise WeakPasswordError("Password must contain at least one uppercase letter")
        if not any(char.isdigit() for char in raw_password):
            raise WeakPasswordError("Password must contain at least one digit")