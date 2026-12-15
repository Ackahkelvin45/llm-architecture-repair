"""Domain layer: core business entities and value objects.

This module has no dependencies on any other layer. It defines the
fundamental concepts of the "user registration" feature.
"""

import re
from dataclasses import dataclass, field
from datetime import datetime


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain rules."""


class WeakPasswordError(DomainError):
    """Raised when a password does not satisfy domain rules."""


@dataclass(frozen=True)
class Email:
    """Value object representing a validated email address.

    Encapsulates the validation rule for what counts as an email in
    this domain, keeping that logic out of services and entities.
    """

    value: str

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __post_init__(self):
        if not self._PATTERN.match(self.value):
            raise InvalidEmailError(f"Invalid email address: {self.value!r}")

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Password:
    """Value object representing a validated raw password.

    Real systems would hash this before persistence; hashing is a
    concern delegated to the application/infrastructure layers.
    """

    value: str

    def __post_init__(self):
        if len(self.value) < 8:
            raise WeakPasswordError("Password must be at least 8 characters long")
        if self.value.lower() == self.value:
            raise WeakPasswordError("Password must contain an uppercase letter")


@dataclass
class User:
    """Core domain entity representing a registered user.

    A User is uniquely identified by its email address in this
    simplified model. It carries only data and invariants relevant
    to the business domain, never persistence or transport details.
    """

    user_id: str
    email: Email
    password_hash: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    is_active: bool = True

    def deactivate(self) -> None:
        """Domain behaviour: deactivate a user account."""
        self.is_active = False