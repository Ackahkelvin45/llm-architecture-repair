"""Domain entities and value objects for the user registration feature."""

import re
import uuid


class InvalidEmailError(Exception):
    """Raised when an email address fails domain validation rules."""


class WeakPasswordError(Exception):
    """Raised when a password does not satisfy the domain's strength policy."""


class EmailAddress:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, raw_value: str):
        if not raw_value or not self._PATTERN.match(raw_value):
            raise InvalidEmailError(f"'{raw_value}' is not a valid email address")
        self._value = raw_value.lower().strip()

    @property
    def value(self) -> str:
        """Return the normalized email string."""
        return self._value

    def __eq__(self, other):
        return isinstance(other, EmailAddress) and self._value == other._value

    def __hash__(self):
        return hash(self._value)

    def __str__(self):
        return self._value


class User:
    """Domain entity representing a registered user."""

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, user_id: str, username: str, email: EmailAddress, password_hash: str):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @classmethod
    def create(cls, username: str, email: EmailAddress, password_hash: str) -> "User":
        """Factory method that assembles a new User with a generated identifier."""
        if not username or not username.strip():
            raise ValueError("username must not be empty")
        user_id = str(uuid.uuid4())
        return cls(user_id=user_id, username=username.strip(), email=email, password_hash=password_hash)

    @staticmethod
    def validate_password_strength(raw_password: str) -> None:
        """Enforce the domain's minimum password strength policy."""
        if raw_password is None or len(raw_password) < User.MIN_PASSWORD_LENGTH:
            raise WeakPasswordError(
                f"password must be at least {User.MIN_PASSWORD_LENGTH} characters long"
            )

    def __repr__(self):
        return f"User(user_id={self.user_id!r}, username={self.username!r}, email={self.email!s})"