"""Domain layer: core entities and abstract interfaces for user registration."""

from abc import ABC, abstractmethod
from typing import Optional


class User:
    """Represents a registered user in the system.

    This is a pure domain entity with no framework or infrastructure
    dependencies.
    """

    def __init__(self, user_id: int, username: str, email: str):
        self.user_id = user_id
        self.username = username
        self.email = email

    def __repr__(self) -> str:
        return f"User(id={self.user_id}, username={self.username!r}, email={self.email!r})"


class UsernameTakenError(Exception):
    """Raised when an attempt is made to register a username that already exists."""


class InvalidRegistrationError(Exception):
    """Raised when registration input data fails domain validation rules."""


class UserRepository(ABC):
    """Abstract persistence interface for the User aggregate.

    Defined in the domain layer so that application code depends only on
    this interface, while concrete storage mechanisms live in the
    infrastructure layer and implement this contract.
    """

    @abstractmethod
    def get_by_username(self, username: str) -> Optional[User]:
        """Return a User with the given username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""
        raise NotImplementedError

    @abstractmethod
    def next_identity(self) -> int:
        """Produce a new unique identifier for a User."""
        raise NotImplementedError


class EmailGatewayInterface(ABC):
    """Abstract boundary representing an external email delivery system.

    This interface models the integration point with an external system
    (an email provider). Concrete, framework/network specific
    implementations live in the infrastructure layer.

    properties: external
    """

    @abstractmethod
    def send_welcome_email(self, user: User) -> None:
        """Send a welcome email to the newly registered user."""
        raise NotImplementedError