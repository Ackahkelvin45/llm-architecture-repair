"""Domain layer: core entities and value objects for user registration."""

import re


class DomainError(Exception):
    """Raised when domain invariants are violated."""


class Email:
    """Value object representing a validated email address."""

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, address: str):
        if not address or not self._PATTERN.match(address):
            raise DomainError(f"Invalid email address: {address!r}")
        self._address = address.lower()

    @property
    def address(self) -> str:
        """Return the normalized email string."""
        return self._address

    def __eq__(self, other):
        return isinstance(other, Email) and self._address == other._address

    def __repr__(self):
        return f"Email({self._address!r})"


class User:
    """Entity representing a registered user of the system."""

    def __init__(self, user_id: int, username: str, email: Email, password_hash: str):
        if not username or len(username) < 3:
            raise DomainError("Username must be at least 3 characters long")
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def matches_password_hash(self, candidate_hash: str) -> bool:
        """Check whether the given hash matches the stored password hash."""
        return self.password_hash == candidate_hash

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email!r})"