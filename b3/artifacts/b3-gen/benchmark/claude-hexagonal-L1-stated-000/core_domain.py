"""Core domain module: entities and domain-level exceptions for user registration."""
from dataclasses import dataclass
import re


class DomainError(Exception):
    """Base class for all domain-related errors."""
    pass


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain validation rules."""
    pass


class DuplicateUserError(DomainError):
    """Raised when attempting to register a user that already exists."""
    pass


_EMAIL_PATTERN = re.compile(r"[^@]+@[^@]+\.[^@]+")


@dataclass
class User:
    """Represents a registered user within the domain model."""
    user_id: str
    name: str
    email: str

    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise DomainError("User name must not be empty")
        if not _EMAIL_PATTERN.match(self.email):
            raise InvalidEmailError(f"Invalid email address: {self.email}")