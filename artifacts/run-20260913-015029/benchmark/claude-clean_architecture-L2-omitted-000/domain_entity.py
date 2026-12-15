"""Domain layer: core business entities and rules, independent of frameworks."""

import uuid


class DomainError(Exception):
    """Base exception for domain rule violations."""
    pass


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain rules."""
    pass


class User:
    """Domain entity representing a registered user.

    Encapsulates identity and invariants of a user account, independent
    of how it is persisted or presented.
    """

    def __init__(self, user_id: str, email: str, password_hash: str):
        if "@" not in email or "." not in email:
            raise InvalidEmailError(f"Email '{email}' is not valid")
        self.user_id = user_id
        self.email = email.lower().strip()
        self.password_hash = password_hash

    @staticmethod
    def new(email: str, password_hash: str) -> "User":
        """Factory method to create a new User with a generated identifier."""
        return User(user_id=str(uuid.uuid4()), email=email, password_hash=password_hash)

    def __repr__(self):
        return f"User(id={self.user_id}, email={self.email})"