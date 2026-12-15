"""Domain layer: entities and value objects for user registration."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import re


@dataclass(frozen=True)
class Email:
    """Value object representing a validated email address."""
    value: str

    def __post_init__(self):
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", self.value):
            raise ValueError(f"Invalid email: {self.value}")


@dataclass
class User:
    """Domain entity representing a registered user."""
    user_id: str
    email: Email
    display_name: str
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    active: bool = True

    def deactivate(self) -> None:
        """Business rule: a user can be deactivated."""
        self.active = False


class UserRegistrationPolicy:
    """Domain policy enforcing rules for user registration."""

    RESERVED_NAMES = {"admin", "root", "system"}

    def validate(self, email: Email, display_name: str) -> None:
        """Ensure the registration request satisfies domain invariants."""
        if not display_name or len(display_name.strip()) < 2:
            raise ValueError("Display name too short")
        if display_name.strip().lower() in self.RESERVED_NAMES:
            raise ValueError("Display name is reserved")
        if email.value.endswith("@example.com"):
            raise ValueError("Disposable domain not allowed")