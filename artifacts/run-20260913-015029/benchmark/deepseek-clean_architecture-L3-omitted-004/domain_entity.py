"""Domain layer: entities, value rules, and boundary contracts.

This module has no dependencies on other layers; it defines the
interfaces (ports) that infrastructure must satisfy.
"""

import hashlib
import re
import uuid
from dataclasses import dataclass, field
from typing import Optional, Protocol

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class RegistrationError(Exception):
    """Raised when a registration request violates a domain rule."""


def validate_email(email: str) -> bool:
    """Return True when the email looks structurally valid."""
    return bool(_EMAIL_RE.match(email))


def validate_password(password: str) -> bool:
    """Return True when the password meets minimum complexity."""
    return len(password) >= 8


@dataclass
class User:
    """A registered user aggregate root."""

    user_id: str
    email: str
    display_name: str
    password_hash: str
    active: bool = field(default=True)

    @classmethod
    def create(
        cls,
        email: str,
        display_name: str,
        password_hash: str,
    ) -> "User":
        """Build a fresh, active user with a generated identifier."""
        return cls(
            user_id=str(uuid.uuid4()),
            email=email,
            display_name=display_name,
            password_hash=password_hash,
        )


class UserRepository(Protocol):
    """Port describing persistence operations for users."""

    def add(self, user: User) -> None:
        """Persist a newly created user."""
        ...

    def find_by_email(self, email: str) -> Optional[User]:
        """Return the user with the given email, if any."""
        ...

    def find_by_id(self, user_id: str) -> Optional[User]:
        """Return the user with the given identifier, if any."""
        ...


class PasswordHasher(Protocol):
    """Port describing password hashing behaviour."""

    def hash(self, password: str) -> str:
        """Return a stable, non-reversible representation of the password."""
        ...