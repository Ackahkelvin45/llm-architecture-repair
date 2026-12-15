"""Port describing outbound notification behaviour required by the core."""

from abc import ABC, abstractmethod
from core_domain import Order


class NotificationPort(ABC):
    """Port for sending notifications about order lifecycle events."""

    @abstractmethod
    def notify_order_confirmed(self, order: Order) -> None:
        """Notify interested parties that an order has been confirmed."""

    @abstractmethod
    def notify_order_rejected(self, order: Order, reason: str) -> None:
        """Notify interested parties that an order has been rejected."""