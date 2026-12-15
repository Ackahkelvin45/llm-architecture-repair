"""Ports required by the application layer but implemented by infrastructure."""

from abc import ABC, abstractmethod


class NotificationGateway(ABC):
    """Port for sending notifications about order events to external systems."""

    @abstractmethod
    def notify_order_placed(self, order, customer):
        """Notifies interested parties that an order has been placed."""
        raise NotImplementedError


class IdGenerator(ABC):
    """Port for generating unique identifiers for new entities."""

    @abstractmethod
    def generate(self) -> str:
        """Generates a new unique identifier string."""
        raise NotImplementedError