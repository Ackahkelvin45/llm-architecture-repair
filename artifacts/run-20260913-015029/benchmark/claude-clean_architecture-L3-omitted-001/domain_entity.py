"""Domain layer: core entities for the user registration feature."""

from dataclasses import dataclass, field
import uuid


class DomainError(Exception):
    """Raised when a domain invariant is violated."""


@dataclass
class User:
    """User entity representing a registered account.

    Encapsulates the core business rules for a user: an email address,
    a hashed password, and a unique identifier. This class has no
    knowledge of databases, frameworks, or delivery mechanisms.
    """

    email: str
    hashed_password: str
    user_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def __post_init__(self):
        if not self.email or "@" not in self.email:
            raise DomainError(f"Invalid email address: {self.email!r}")
        if not self.hashed_password:
            raise DomainError("Password hash cannot be empty")