"""Domain model entities for the user registration feature."""

import re
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class User:
    """Domain entity representing a registered user account."""

    user_id: str
    username: str
    email: str
    password_hash: str
    created_at: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> dict:
        """Return a serialisable representation of the user (without the hash)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
            "created_at": self.created_at.isoformat(),
        }


class UserValidator:
    """Encapsulates validation rules for user account attributes."""

    EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def validate_username(self, username: str) -> None:
        """Raise ValueError if the username is not acceptable."""
        if not username or len(username) < 3:
            raise ValueError("Username must be at least 3 characters long.")

    def validate_email(self, email: str) -> None:
        """Raise ValueError if the email is not well formed."""
        if not self.EMAIL_RE.match(email or ""):
            raise ValueError("Email address is not valid.")

    def validate_password(self, password: str) -> None:
        """Raise ValueError if the password does not meet strength rules."""
        if not password or len(password) < 8:
            raise ValueError("Password must be at least 8 characters long.")