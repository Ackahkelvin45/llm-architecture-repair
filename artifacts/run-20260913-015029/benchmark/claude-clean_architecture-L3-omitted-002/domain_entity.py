"""Domain layer: core business entities, value objects and repository contracts.

This module has no dependencies on any other layer. It defines the pure
business rules and the abstract ports that outer layers must implement.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
import re


class DomainError(Exception):
    """Raised when a business rule is violated within the domain layer."""


@dataclass(frozen=True)
class EmailAddress:
    """Value object representing a validated email address.

    Encapsulates the invariant that an email must match a basic pattern.
    """

    value: str

    _EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __post_init__(self):
        if not self._EMAIL_RE.match(self.value):
            raise DomainError(f"Invalid email address: {self.value!r}")

    def __str__(self) -> str:
        return self.value


@dataclass
class User:
    """Core entity representing a registered user of the system.

    Holds identity and state, and enforces invariants related to a user's
    lifecycle (e.g. activation).
    """

    user_id: str
    username: str
    email: EmailAddress
    created_at: datetime = field(default_factory=datetime.utcnow)
    is_active: bool = True

    def deactivate(self) -> None:
        """Deactivate the user, enforcing the invariant that only active
        users can be deactivated."""
        if not self.is_active:
            raise DomainError("User is already inactive.")
        self.is_active = False


class UserRepository(ABC):
    """Repository port (interface) defined by the domain layer.

    Concrete persistence mechanisms live in the infrastructure layer and
    must implement this contract.
    """

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a user entity."""
        raise NotImplementedError

    @abstractmethod
    def get_by_username(self, username: str) -> "User | None":
        """Retrieve a user by username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def get_by_email(self, email: str) -> "User | None":
        """Retrieve a user by email, or None if not found."""
        raise NotImplementedError