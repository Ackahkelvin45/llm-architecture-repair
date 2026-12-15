"""Ports layer: abstract interfaces (driven ports) defining what the core
needs from the outside world. Adapters must implement these contracts."""

from abc import ABC, abstractmethod
from typing import Optional

from core_domain import User


class UserRepositoryPort(ABC):
    """Port describing persistence operations required by the application core."""

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError

    @abstractmethod
    def find_by_username(self, username: str) -> Optional[User]:
        """Retrieve a user by username, or None if not found."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Port describing outbound notification operations for the core."""

    @abstractmethod
    def notify_registration(self, user: User) -> None:
        """Notify some external channel that a user has registered."""
        raise NotImplementedError