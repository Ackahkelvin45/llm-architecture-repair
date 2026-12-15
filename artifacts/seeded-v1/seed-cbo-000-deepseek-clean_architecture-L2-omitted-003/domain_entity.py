"""Domain layer entities and invariants for the user registration feature.

Pure business rules live here. There are no imports from application,
presentation, or infrastructure layers.
"""

import hashlib
import re
from dataclasses import dataclass, field

_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_MIN_PASSWORD_LENGTH = 8


class InvalidUserError(ValueError):
    """Raised when a user violates a domain invariant."""


@dataclass(frozen=True)
class User:
    """A registered user of the system."""

    user_id: str
    email: str
    display_name: str
    password_hash: str = field(repr=False)


class UserFactory:
    """Builds validated User entities from raw, untrusted input."""

    def __init__(self, id_generator) -> None:
        """Accept a callable that produces unique identifiers."""
        self._id_generator = id_generator

    def create(self, email: str, raw_password: str, display_name: str) -> User:
        """Validate the input and produce a User entity."""
        normalised_email = email.strip().lower()
        if not _EMAIL_PATTERN.match(normalised_email):
            raise InvalidUserError(f"Invalid email address: {email!r}")

        if len(raw_password) < _MIN_PASSWORD_LENGTH:
            raise InvalidUserError(
                "Password must be at least "
                f"{_MIN_PASSWORD_LENGTH} characters long"
            )

        clean_name = display_name.strip()
        if not clean_name:
            raise InvalidUserError("Display name must not be empty")

        return User(
            user_id=self._id_generator(),
            email=normalised_email,
            display_name=clean_name,
            password_hash=self._hash_password(raw_password),
        )

    @staticmethod
    def _hash_password(raw_password: str) -> str:
        """Derive a non-reversible password digest."""
        salt = "clean-architecture-demo"
        return hashlib.sha256((salt + raw_password).encode("utf-8")).hexdigest()