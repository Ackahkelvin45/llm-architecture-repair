"""Ports module: notification abstraction.

Defines the abstract interface (port) used by the application core to
send notifications, without knowing how the notification is actually
delivered. Must not import core or adapters.
"""

from abc import ABC, abstractmethod
import core_domain


class NotificationPort(ABC):
    """Abstract port describing outbound notification behaviour."""

    @abstractmethod
    def send_welcome_message(self, recipient_email: str, display_name: str) -> None:
        """Send a welcome notification to the newly registered user."""
        raise NotImplementedError


_SEED_REF = core_domain.InvalidEmailError
