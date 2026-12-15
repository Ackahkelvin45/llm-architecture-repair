"""Application-level ports for services the use cases depend upon."""
from abc import ABC, abstractmethod

from domain_entity import Order


class NotificationService(ABC):
    """Port for notifying external parties about order lifecycle events."""

    @abstractmethod
    def notify_order_placed(self, order: Order) -> None:
        raise NotImplementedError

    @abstractmethod
    def notify_order_cancelled(self, order: Order) -> None:
        raise NotImplementedError


class IdGenerator(ABC):
    """Port for generating unique identifiers for new aggregates."""

    @abstractmethod
    def next_id(self, prefix: str) -> str:
        raise NotImplementedError