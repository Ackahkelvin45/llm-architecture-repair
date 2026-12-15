"""Core domain module.

Contains the pure business entities and domain-specific exceptions for the
user registration feature. This module has no knowledge of ports or
adapters and must never import them.
"""

from dataclasses import dataclass, field
from datetime import datetime


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not meet domain validation rules."""


class UserAlreadyExistsError(DomainError):
    """Raised when attempting to register a user that already exists."""


@dataclass
class User:
    """Represents a registered user within the domain.

    This is a plain data entity with a small amount of self-validation
    logic. It knows nothing about persistence or delivery mechanisms.
    """

    email: str
    name: str
    created_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if "@" not in self.email or "." not in self.email.split("@")[-1]:
            raise InvalidEmailError(f"Invalid email address: {self.email}")
        if not self.name.strip():
            raise DomainError("User name must not be empty")

    def display_name(self) -> str:
        """Return a human friendly representation of the user."""
        return f"{self.name} <{self.email}>"