import re
from datetime import datetime


class DomainError(Exception):
    """Base exception for domain-level errors."""


class InvalidEmailError(DomainError):
    """Raised when an email address fails domain validation rules."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, address: str):
        if not self._PATTERN.match(address or ""):
            raise InvalidEmailError(f"'{address}' is not a valid email address")
        self._address = address.lower().strip()

    @property
    def value(self) -> str:
        return self._address

    def __eq__(self, other):
        return isinstance(other, Email) and self._address == other._address

    def __hash__(self):
        return hash(self._address)

    def __str__(self):
        return self._address


class User:
    """Domain entity representing a registered user."""

    def __init__(self, user_id: int, username: str, email: Email, hashed_password: str):
        if not username or len(username.strip()) < 3:
            raise DomainError("Username must be at least 3 characters long")
        self.user_id = user_id
        self.username = username.strip()
        self.email = email
        self.hashed_password = hashed_password
        self.created_at = datetime.utcnow()

    def to_public_dict(self) -> dict:
        """Return a representation safe for external exposure (no password)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email.value,
            "created_at": self.created_at.isoformat(),
        }