"""Ports module: abstract boundaries the core depends on.

Ports define the contracts that adapters must fulfil. They must stay
independent from both the core (no business logic knowledge) and from any
concrete adapter implementation.
"""

from abc import ABC, abstractmethod


class UserRepositoryPort(ABC):
    """Outbound port describing persistence operations for users."""

    @abstractmethod
    def find_by_username(self, username: str):
        """Return the stored user data for a username, or None if absent."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user_id: str, username: str, email: str) -> None:
        """Persist a user's data."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Outbound port describing how the system notifies external parties."""

    @abstractmethod
    def notify(self, username: str, email: str) -> None:
        """Send a notification about a newly registered user."""
        raise NotImplementedError