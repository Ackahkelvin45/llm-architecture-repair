"""Abstract interfaces required by the application layer, implemented by infrastructure."""

from abc import ABC, abstractmethod


class NotificationGateway(ABC):
    """Abstract gateway for dispatching order-related notifications."""

    @abstractmethod
    def notify_order_placed(self, order):
        """Notify interested parties that an order has been placed."""
        raise NotImplementedError

    @abstractmethod
    def notify_order_cancelled(self, order):
        """Notify interested parties that an order has been cancelled."""
        raise NotImplementedError


class IdGenerator(ABC):
    """Abstract generator responsible for producing unique identifiers."""

    @abstractmethod
    def next_id(self):
        """Produce and return the next unique identifier."""
        raise NotImplementedError