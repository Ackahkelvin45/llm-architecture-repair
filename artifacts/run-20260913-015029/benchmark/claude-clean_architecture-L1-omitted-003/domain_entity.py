"""Domain layer: core business entities and value objects.

This module has no dependencies on any other layer. It defines the
fundamental concepts of the "user registration" feature.
"""
import re
from dataclasses import dataclass, field
from datetime import datetime


class DomainError(Exception):
    """Base exception for domain rule violations."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not match the expected format."""


class WeakPasswordError(DomainError):
    """Raised when a password does not satisfy the minimum strength policy."""


@dataclass(frozen=True)
class Email:
    """Value object representing a validated email address.

    Validation happens at construction time so that an Email instance
    is always guaranteed to be well-formed.
    """
    address: str

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __post_init__(self):
        if not self._PATTERN.match(self.address):
            raise InvalidEmailError(f"Invalid email address: {self.address!r}")

    def __str__(self) -> str:
        return self.address


@dataclass
class User:
    """Core domain entity representing a registered user.

    A User encapsulates identity and state that are meaningful to the
    business, independent of how it is stored or presented.
    """
    user_id: int
    email: Email
    password_hash: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    is_active: bool = True

    def deactivate(self) -> None:
        """Mark the user as inactive."""
        self.is_active = False

    def rehash_password(self, new_hash: str) -> None:
        """Replace the stored password hash with a new one."""
        self.password_hash = new_hash