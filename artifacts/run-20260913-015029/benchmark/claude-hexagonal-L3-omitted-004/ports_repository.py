"""Ports layer: abstract interfaces (boundaries) the core depends on.

These ports define the contracts that infrastructure adapters must
implement, following the Hexagonal (Ports & Adapters) pattern. The core
application never depends on concrete adapters, only on these
abstractions.
"""

from abc import ABC, abstractmethod
from typing import Optional

from core_domain import User


class UserRepositoryPort(ABC):
    """Outbound port for persisting and retrieving users."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def find_by_username(self, username: str) -> Optional[User]:
        """Return a user by username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Return a user by email, or None if not found."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Outbound port for sending notifications to users."""

    @abstractmethod
    def send_welcome_message(self, user: User) -> None:
        """Send a welcome notification to a newly registered user."""
        raise NotImplementedError