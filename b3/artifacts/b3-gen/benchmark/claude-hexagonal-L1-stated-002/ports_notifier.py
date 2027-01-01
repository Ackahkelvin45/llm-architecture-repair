"""Port definition for outbound notifications.

Like ports_repository.py, this module stays free of core and adapter
imports so it can serve purely as a contract.
"""

from abc import ABC, abstractmethod


class NotificationPort(ABC):
    """Abstract boundary for sending notifications to users."""

    @abstractmethod
    def send_welcome_message(self, email: str, username: str) -> None:
        """Send a welcome notification to the given email address."""
        raise NotImplementedError