"""Domain layer: core entities, value objects, and repository interfaces."""

from abc import ABC, abstractmethod
import re


class User:
    """Represents a registered user in the system."""

    def __init__(self, user_id: int, username: str, email: str):
        self.user_id = user_id
        self.username = username
        self.email = email

    def __repr__(self):
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email!r})"


class DomainError(Exception):
    """Base class for domain-level errors."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not meet domain validation rules."""


class UserAlreadyExistsError(DomainError):
    """Raised when attempting to register a user that already exists."""


class UserRepository(ABC):
    """Abstract repository interface for persisting and retrieving users.

    Concrete implementations live in the infrastructure layer. The domain
    layer only depends on this abstraction, never on a concrete storage
    mechanism.
    """

    @abstractmethod
    def get_by_username(self, username: str):
        """Return a User with the given username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def add(self, user: "User") -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def next_id(self) -> int:
        """Generate the next available user id."""
        raise NotImplementedError


def validate_email(email: str) -> None:
    """Domain rule: validate the basic shape of an email address."""
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    if not re.match(pattern, email):
        raise InvalidEmailError(f"Invalid email address: {email!r}")