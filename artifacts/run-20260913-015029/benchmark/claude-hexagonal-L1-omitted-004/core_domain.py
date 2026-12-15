"""Domain layer: core business entities for the User Registration feature."""

import re
import uuid


class User:
    """Represents a registered user in the system.

    This is a pure domain entity with no dependency on infrastructure
    or frameworks, as required by the Hexagonal Architecture pattern.
    """

    def __init__(self, username: str, email: str, user_id: str = None):
        if not username or not username.strip():
            raise ValueError("Username must not be empty")
        if not self._is_valid_email(email):
            raise ValueError(f"Invalid email address: {email}")

        self.user_id = user_id or str(uuid.uuid4())
        self.username = username.strip()
        self.email = email.strip().lower()
        self.active = True

    @staticmethod
    def _is_valid_email(email: str) -> bool:
        if not email:
            return False
        pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        return re.match(pattern, email) is not None

    def deactivate(self):
        """Deactivate the user account."""
        self.active = False

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username}, email={self.email})"


class DomainError(Exception):
    """Raised when a domain invariant is violated."""
    pass