"""Domain layer: core entities and value objects for user registration."""

from dataclasses import dataclass
import re


class InvalidEmailError(Exception):
    """Raised when an email address does not satisfy the domain's format rules."""


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a user whose email is already taken."""


_EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass(frozen=True)
class Email:
    """Value object representing a validated email address.

    Encapsulates the invariant that an email must match a basic
    RFC-like pattern. Instances are immutable once created.
    """

    value: str

    def __post_init__(self) -> None:
        if not _EMAIL_PATTERN.match(self.value):
            raise InvalidEmailError(f"'{self.value}' is not a valid email address")


@dataclass
class User:
    """Domain entity representing a registered user.

    A User is uniquely identified by its email address and carries
    the minimal information required by the business domain.
    """

    user_id: int
    email: Email
    display_name: str

    def rename(self, new_display_name: str) -> None:
        """Change the user's display name, enforcing a non-empty invariant."""
        if not new_display_name.strip():
            raise ValueError("display_name must not be empty")
        self.display_name = new_display_name