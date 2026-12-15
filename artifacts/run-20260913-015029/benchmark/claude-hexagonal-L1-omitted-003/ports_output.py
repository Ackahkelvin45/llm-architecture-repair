"""Outbound port definitions for the Hexagonal Architecture.

Outbound (driven) ports define the contracts that the application core
depends on. Secondary/driven adapters implement these ports to provide
concrete infrastructure such as persistence and notification mechanisms.
"""

from abc import ABC, abstractmethod


class UserRepositoryPort(ABC):
    """Abstract outbound port for user persistence operations."""

    @abstractmethod
    def find_by_username(self, username: str):
        """Return a User with the given username, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user):
        """Persist the given user entity."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Abstract outbound port for sending notifications to users."""

    @abstractmethod
    def notify(self, message: str):
        """Send a notification message."""
        raise NotImplementedError