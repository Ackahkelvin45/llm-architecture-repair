"""Domain layer: core business entities and repository interface.

This module has zero dependencies on any other layer. It defines the
User entity, domain-specific exceptions, and the abstract repository
contract that outer layers must implement.
"""

from abc import ABC, abstractmethod


class DomainError(Exception):
    """Base class for all domain-level errors."""


class UserAlreadyExistsError(DomainError):
    """Raised when attempting to register a user whose email already exists."""


class InvalidUserDataError(DomainError):
    """Raised when user data fails basic domain validation rules."""


class User:
    """Represents a registered user in the system.

    This is a plain domain entity: it carries state and enforces
    invariants about itself, but knows nothing about how it is stored
    or presented.
    """

    def __init__(self, name: str, email: str, password_hash: str):
        if not name or not name.strip():
            raise InvalidUserDataError("User name must not be empty.")
        if not email or "@" not in email:
            raise InvalidUserDataError("User email is invalid.")
        if not password_hash:
            raise InvalidUserDataError("Password hash must not be empty.")

        self.name = name.strip()
        self.email = email.strip().lower()
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(name={self.name!r}, email={self.email!r})"


class UserRepository(ABC):
    """Abstract repository contract for persisting and retrieving users.

    Infrastructure implementations must fulfil this interface so that
    the application layer can remain independent of storage details.
    """

    @abstractmethod
    def add_user(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def get_user_by_email(self, email: str):
        """Return the User with the given email, or None if not found."""
        raise NotImplementedError