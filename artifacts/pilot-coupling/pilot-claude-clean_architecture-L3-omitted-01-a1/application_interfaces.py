"""Ports (interfaces) required by application use cases, implemented by infrastructure."""

from abc import ABC, abstractmethod


class IdGenerator(ABC):
    """Contract for generating unique identifiers."""

    @abstractmethod
    def next_id(self) -> str:
        """Return a new unique identifier."""
        raise NotImplementedError


class NotificationGateway(ABC):
    """Contract for sending notifications about domain events."""

    @abstractmethod
    def notify_order_placed(self, customer_id: str, order_id: str):
        """Notify that an order has been placed."""
        raise NotImplementedError