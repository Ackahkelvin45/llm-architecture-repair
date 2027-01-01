"""Domain layer: core business entities and domain-specific exceptions.

This module has no dependencies on any other layer. It defines the
fundamental concepts of the "user registration" feature.
"""


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidUserDataError(DomainError):
    """Raised when user data violates domain invariants."""


class EmailAlreadyUsedError(DomainError):
    """Raised when attempting to register an email that already exists."""


class User:
    """Represents a registered user within the domain.

    The User entity enforces its own basic invariants (non-empty
    username/email) independent of any persistence or delivery mechanism.
    """

    def __init__(self, user_id, username, email, password_hash):
        if not username or not isinstance(username, str):
            raise InvalidUserDataError("Username must be a non-empty string.")
        if not email or "@" not in email:
            raise InvalidUserDataError("Email must be a valid non-empty string.")
        if not password_hash:
            raise InvalidUserDataError("Password hash must not be empty.")

        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email!r})"

    def matches_password_hash(self, candidate_hash):
        """Return True if the supplied hash matches the stored password hash."""
        return self.password_hash == candidate_hash