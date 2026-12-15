"""Domain layer: pure business entities with no external dependencies."""

from dataclasses import dataclass, field
import uuid


class DomainError(Exception):
    """Base class for domain-level errors."""


class UserAlreadyExistsError(DomainError):
    """Raised when attempting to register a user that already exists."""


class InvalidUserDataError(DomainError):
    """Raised when user data fails domain validation rules."""


@dataclass
class User:
    """Represents a registered user in the system.

    This is a core domain entity, independent of any persistence or
    delivery mechanism (hexagonal architecture 'core').
    """

    username: str
    email: str
    user_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def validate(self) -> None:
        """Validate invariants of the User entity."""
        if not self.username or len(self.username.strip()) == 0:
            raise InvalidUserDataError("Username must not be empty.")
        if "@" not in self.email:
            raise InvalidUserDataError("Email address is invalid.")