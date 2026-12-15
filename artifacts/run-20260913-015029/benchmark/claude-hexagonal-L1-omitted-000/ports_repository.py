"""Port definitions (interfaces) for the Hexagonal Architecture example.

Ports define the boundary contracts that the application core depends on.
Adapters must implement these abstract interfaces to be plugged into the core.
"""

from abc import ABC, abstractmethod
from typing import Optional
from core_domain import User


class UserRepositoryPort(ABC):
    """Outbound port for persisting and retrieving users.

    Any adapter (in-memory, SQL, NoSQL, etc.) must implement this contract.
    """

    @abstractmethod
    def find_by_username(self, username: str) -> Optional[User]:
        """Return the user with the given username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Outbound port for sending notifications to users."""

    @abstractmethod
    def notify_registration(self, user: User) -> None:
        """Notify that a user has successfully registered."""
        raise NotImplementedError


class RegistrationInputPort(ABC):
    """Inbound port describing the use case exposed to driving adapters."""

    @abstractmethod
    def register_user(self, username: str, email: str) -> User:
        """Register a new user and return the created User entity."""
        raise NotImplementedError