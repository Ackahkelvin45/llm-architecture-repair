"""Domain layer: core business entities and value objects.

This module has no dependencies on other layers. It defines the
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
    """Raised when a password does not meet the minimum security policy."""


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass(frozen=True)
class Email:
    """Value object representing a validated email address.

    Immutable and self-validating: construction fails fast if the
    supplied string is not a plausible email address.
    """

    value: str

    def __post_init__(self):
        if not _EMAIL_RE.match(self.value):
            raise InvalidEmailError(f"'{self.value}' is not a valid email address")

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Password:
    """Value object representing a validated (already hashed-ready) password.

    Enforces a minimal strength policy: at least 8 characters and at
    least one digit.
    """

    value: str

    def __post_init__(self):
        if len(self.value) < 8 or not any(ch.isdigit() for ch in self.value):
            raise WeakPasswordError(
                "Password must be at least 8 characters and contain a digit"
            )


@dataclass
class User:
    """Core domain entity representing a registered user.

    Encapsulates identity and the invariants that must always hold
    for a user within the system.
    """

    user_id: str
    email: Email
    password_hash: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    is_active: bool = True

    def deactivate(self) -> None:
        """Domain behaviour: deactivate the user account."""
        self.is_active = False