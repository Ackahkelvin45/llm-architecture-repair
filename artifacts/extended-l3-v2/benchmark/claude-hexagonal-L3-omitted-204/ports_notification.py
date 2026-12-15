"""Outbound port describing how the core sends order notifications."""

from abc import ABC, abstractmethod


class NotificationPort(ABC):
    """Port defining notification operations required by the core."""

    @abstractmethod
    def notify_order_placed(self, order):
        """Notify interested parties that an order was placed."""
        raise NotImplementedError

    @abstractmethod
    def notify_order_cancelled(self, order):
        """Notify interested parties that an order was cancelled."""
        raise NotImplementedError