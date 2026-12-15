"""Notification port interface (driven port)."""

from abc import ABC, abstractmethod


class NotificationPort(ABC):
    """Abstract interface for sending notifications to customers."""

    @abstractmethod
    def notify(self, customer_id: str, message: str) -> None:
        """Send a notification message to the given customer."""
        raise NotImplementedError