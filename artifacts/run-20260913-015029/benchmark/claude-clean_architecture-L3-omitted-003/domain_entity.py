"""Domain layer: core business entities and value objects.

This module has no dependencies on any other layer. It defines the
fundamental concepts of the "user registration" feature.
"""

import re
import uuid
from dataclasses import dataclass, field


class InvalidEmailError(Exception):
    """Raised when an email address does not satisfy domain rules."""


class WeakPasswordError(Exception):
    """Raised when a password does not meet minimum security requirements."""


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass(frozen=True)
class Email:
    """Value object representing a validated email address."""

    value: str

    def __post_init__(self):
        if not _EMAIL_RE.match(self.value):
            raise InvalidEmailError(f"'{self.value}' is not a valid email address")


@dataclass(frozen=True)
class Password:
    """Value object representing a validated raw password.

    Note: hashing is an infrastructure concern; this only enforces
    domain-level strength rules.
    """

    value: str

    def __post_init__(self):
        if len(self.value) < 8:
            raise WeakPasswordError("Password must be at least 8 characters long")
        if self.value.lower() == self.value:
            raise WeakPasswordError("Password must contain at least one uppercase letter")


@dataclass
class User:
    """Domain entity representing a registered user.

    Encapsulates identity and the state relevant to registration.
    """

    email: Email
    password_hash: str
    user_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    is_active: bool = True

    def deactivate(self) -> None:
        """Business rule: a user can be deactivated."""
        self.is_active = False