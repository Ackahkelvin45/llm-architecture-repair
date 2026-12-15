"""Notification port module.

Defines the abstract boundary (port) used by the core to send
notifications (e.g. welcome messages) to users. Must not import
core or adapters.
"""

from abc import ABC, abstractmethod
from typing import Any


class NotificationPort(ABC):
    """Abstract port describing outbound notification behaviour."""

    @abstractmethod
    def send_welcome_message(self, user: Any) -> None:
        """Send a welcome notification to the newly registered user."""
        raise NotImplementedError