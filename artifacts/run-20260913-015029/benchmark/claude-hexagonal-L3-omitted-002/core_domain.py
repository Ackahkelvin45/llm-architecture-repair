"""Domain module containing core entities for the user registration feature."""

import re
import uuid


class User:
    """Represents a registered user within the domain core.

    This is a plain domain entity with no external dependencies,
    following the hexagonal architecture principle of keeping the
    core free of infrastructure concerns.
    """

    def __init__(self, username: str, email: str, user_id: str = None):
        if not username or not username.strip():
            raise ValueError("Username must not be empty")
        if not self._is_valid_email(email):
            raise ValueError(f"Invalid email address: {email}")

        self.user_id = user_id or str(uuid.uuid4())
        self.username = username.strip()
        self.email = email.strip().lower()

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        return bool(re.match(pattern, email or ""))

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username}, email={self.email})"