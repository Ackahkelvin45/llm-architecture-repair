"""Domain entities for user registration."""

import re
from dataclasses import dataclass, field


class InvalidEmailError(ValueError):
    """Raised when an email address is malformed."""


class DomainError(ValueError):
    """Base error for domain rule violations."""


@dataclass(frozen=True)
class Email:
    """A validated email address value object."""

    value: str

    def __post_init__(self):
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        if not re.match(pattern, self.value):
            raise InvalidEmailError(f"Malformed email: {self.value!r}")


@dataclass(frozen=True)
class User:
    """A registered user of the application."""

    user_id: str
    email: Email
    display_name: str
    is_active: bool = field(default=True)

    def __post_init__(self):
        if not self.display_name or len(self.display_name) < 2:
            raise DomainError("Display name must have at least 2 characters.")