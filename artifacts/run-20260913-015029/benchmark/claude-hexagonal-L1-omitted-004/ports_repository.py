"""Ports layer: abstract interfaces (boundaries) that the core depends on.

These ports define the contract between the application core and the
outside world. Adapters must implement these interfaces.
"""

from abc import ABC, abstractmethod
from core_domain import User


class UserRepositoryPort(ABC):
    """Outbound port describing persistence operations for User entities."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new or updated user."""
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str) -> User:
        """Return a user by email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, user_id: str) -> User:
        """Return a user by id, or None if not found."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Outbound port describing notification capabilities."""

    @abstractmethod
    def send_welcome_message(self, user: User) -> None:
        """Notify the user that registration succeeded."""
        raise NotImplementedError


class RegistrationInboundPort(ABC):
    """Inbound port describing the use-case exposed to driving adapters."""

    @abstractmethod
    def register_user(self, username: str, email: str) -> User:
        """Register a new user and return the created entity."""
        raise NotImplementedError