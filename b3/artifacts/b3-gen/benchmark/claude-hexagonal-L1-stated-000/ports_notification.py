"""Port module defining the notification contract required by the core."""
from abc import ABC, abstractmethod


class NotificationPort(ABC):
    """Abstract port describing how the core requests user notifications."""

    @abstractmethod
    def send_welcome(self, user):
        """Send a welcome notification to the newly registered user."""
        raise NotImplementedError