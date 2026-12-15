"""Domain layer: core business entities, value objects and repository contracts.

This module has no dependencies on any other layer. It defines the pure
business rules and the abstractions that outer layers must satisfy.
"""

from abc import ABC, abstractmethod
import re


class DomainError(Exception):
    """Base exception for all domain rule violations."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain validation rules."""


class WeakPasswordError(DomainError):
    """Raised when a password does not meet the minimal security policy."""


class DuplicateUserError(DomainError):
    """Raised when attempting to register a user that already exists."""


class Email:
    """Value object representing a validated email address.

    Encapsulates the invariant that an email must match a basic pattern.
    """

    _PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, address: str):
        if not self._PATTERN.match(address or ""):
            raise InvalidEmailError(f"'{address}' is not a valid email address")
        self._address = address.lower().strip()

    @property
    def address(self) -> str:
        return self._address

    def __eq__(self, other):
        return isinstance(other, Email) and self._address == other._address

    def __hash__(self):
        return hash(self._address)

    def __str__(self):
        return self._address


class Password:
    """Value object enforcing a minimal password strength policy."""

    MIN_LENGTH = 8

    def __init__(self, raw: str):
        if not raw or len(raw) < self.MIN_LENGTH:
            raise WeakPasswordError(
                f"Password must be at least {self.MIN_LENGTH} characters long"
            )
        if raw.isalpha() or raw.isdigit():
            raise WeakPasswordError(
                "Password must contain both letters and digits"
            )
        self._raw = raw

    def raw(self) -> str:
        return self._raw


class User:
    """The core User entity representing a registered account.

    A User is uniquely identified by its email. It carries only the
    minimal state required by the domain, with behavior expressed through
    explicit methods rather than public mutable attributes.
    """

    def __init__(self, user_id: int, email: Email, password_hash: str, display_name: str):
        self._user_id = user_id
        self._email = email
        self._password_hash = password_hash
        self._display_name = display_name

    @property
    def user_id(self) -> int:
        return self._user_id

    @property
    def email(self) -> Email:
        return self._email

    @property
    def display_name(self) -> str:
        return self._display_name

    @property
    def password_hash(self) -> str:
        return self._password_hash

    def rename(self, new_display_name: str) -> None:
        """Domain behavior: change the display name with a basic invariant."""
        if not new_display_name or not new_display_name.strip():
            raise DomainError("Display name cannot be empty")
        self._display_name = new_display_name.strip()

    def to_dict(self) -> dict:
        return {
            "user_id": self._user_id,
            "email": str(self._email),
            "display_name": self._display_name,
        }


class UserRepository(ABC):
    """Repository interface (port) that the domain/application layer depends on.

    Infrastructure implementations must fulfil this contract. This keeps
    the domain and application layers independent of storage details.
    """

    @abstractmethod
    def find_by_email(self, email: Email):
        """Return a User with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> User:
        """Persist a new user and return it (possibly with an assigned id)."""
        raise NotImplementedError

    @abstractmethod
    def next_id(self) -> int:
        """Provide the next unique identifier for a new user."""
        raise NotImplementedError