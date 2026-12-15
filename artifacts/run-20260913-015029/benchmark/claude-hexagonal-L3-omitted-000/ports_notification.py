"""Ports module: defines the notification port (driven port).

This port abstracts away how the application notifies users of events,
such as a successful registration, without coupling the core to any
particular messaging technology (email, SMS, console, etc.).
"""

from abc import ABC, abstractmethod

from core_domain import User


class NotificationPort(ABC):
    """Abstract port describing how notifications are sent to users."""

    @abstractmethod
    def send_welcome(self, user: User) -> None:
        """Send a welcome notification to the given user."""
        raise NotImplementedError