"""Domain entities and value objects for the user registration feature."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


class Email:
    """Value object representing a validated e-mail address."""

    def __init__(self, value: str) -> None:
        normalized = value.strip().lower()
        if "@" not in normalized or normalized.startswith("@") or normalized.endswith("@"):
            raise ValueError(f"Invalid email address: {value!r}")
        self._value = normalized

    @property
    def value(self) -> str:
        """Return the normalized string representation of the email."""
        return self._value

    def __str__(self) -> str:
        return self._value

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Email) and other._value == self._value

    def __hash__(self) -> int:
        return hash(self._value)


@dataclass
class User:
    """Domain entity representing a registered user."""

    user_id: Optional[int]
    name: str
    email: Email
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def rename(self, new_name: str) -> None:
        """Change the user's display name, rejecting blank values."""
        if not new_name or not new_name.strip():
            raise ValueError("Name must not be blank")
        self.name = new_name.strip()