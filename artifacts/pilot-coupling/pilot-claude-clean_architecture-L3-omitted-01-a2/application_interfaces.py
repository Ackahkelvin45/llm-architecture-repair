from abc import ABC, abstractmethod


class IdGenerator(ABC):
    """Interface describing a service capable of generating unique identifiers."""

    @abstractmethod
    def generate_id(self) -> str:
        """Generates and returns a new unique identifier."""
        raise NotImplementedError


class NotificationService(ABC):
    """Interface describing a service capable of notifying customers."""

    @abstractmethod
    def notify(self, recipient: str, message: str) -> None:
        """Sends a notification message to the given recipient."""
        raise NotImplementedError