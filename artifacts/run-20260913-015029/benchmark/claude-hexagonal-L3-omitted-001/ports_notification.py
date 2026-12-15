"""Port definition for outbound notification behaviour.

This is another driven port: the core application uses it to notify
users without knowing which concrete notification mechanism (email,
SMS, console, etc.) is actually used.
"""

from abc import ABC, abstractmethod


class NotificationPort(ABC):
    """Abstract port for sending notifications to users."""

    @abstractmethod
    def notify(self, recipient_email: str, message: str) -> None:
        """Send a notification message to the given recipient."""
        raise NotImplementedError