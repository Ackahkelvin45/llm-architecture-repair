"""Interfaces required by the application layer but implemented by
outer layers (infrastructure). Kept separate from domain repositories
because they represent application-level concerns (notifications,
id generation) rather than persistence of domain entities.
"""

from abc import ABC, abstractmethod


class NotificationGateway(ABC):
    """Contract for notifying external parties about order events."""

    @abstractmethod
    def notify_order_placed(self, order) -> None:
        raise NotImplementedError


class IdGenerator(ABC):
    """Contract for generating unique identifiers for new entities."""

    @abstractmethod
    def generate(self) -> str:
        raise NotImplementedError