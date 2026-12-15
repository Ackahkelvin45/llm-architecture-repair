"""
Domain layer: entities and value objects for the user registration feature.
No imports from application, presentation, or infrastructure.
"""

from dataclasses import dataclass, field
from datetime import datetime
import re


@dataclass
class Email:
    """Value object representing a validated email address.

    properties: immutable
    """
    value: str

    def __post_init__(self):
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        if not re.match(pattern, self.value):
            raise ValueError(f"Invalid email address: {self.value}")

    def __str__(self):
        return self.value


@dataclass
class User:
    """Domain entity representing a registered user.

    properties: entity
    """
    user_id: str
    email: Email
    display_name: str
    created_at: datetime = field(default_factory=datetime.utcnow)

    def rename(self, new_name: str) -> None:
        if not new_name or len(new_name.strip()) < 2:
            raise ValueError("Display name must be at least 2 characters")
        self.display_name = new_name.strip()

