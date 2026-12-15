"""Domain layer: core entity definitions."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class User:
    """A registered user of the system."""

    user_id: str
    username: str
    email: str
    password_hash: str
    created_at: datetime