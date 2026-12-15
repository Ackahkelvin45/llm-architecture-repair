"""Port describing outbound notification capabilities."""
from abc import ABC, abstractmethod


class NotificationSender(ABC):
    """Abstract port used to notify customers about order events."""

    @abstractmethod
    def send(self, recipient: str, subject: str, message: str) -> None:
        """Send a notification message to the given recipient."""