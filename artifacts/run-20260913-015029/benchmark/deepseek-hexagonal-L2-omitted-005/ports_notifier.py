"""Port definition for outgoing notification concerns."""

from abc import ABC, abstractmethod

from core_models import User


class WelcomeNotifier(ABC):
    """Abstract port for sending a welcome message to a new user."""

    @abstractmethod
    def send_welcome(self, user: User) -> None:
        """Send a welcome notification to the given user."""
        raise NotImplementedError