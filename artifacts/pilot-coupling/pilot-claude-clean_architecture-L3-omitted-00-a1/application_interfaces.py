"""Application-level ports for external services required by use cases."""

from abc import ABC, abstractmethod
from decimal import Decimal

from domain_entity import Order


class PaymentGateway(ABC):
    """Abstract port for charging a customer for an order."""

    @abstractmethod
    def charge(self, customer_id: str, amount: Decimal, currency: str) -> bool:
        """Attempt to charge the customer, returning True on success."""
        raise NotImplementedError


class NotificationService(ABC):
    """Abstract port for notifying interested parties about order events."""

    @abstractmethod
    def notify_order_placed(self, order: Order) -> None:
        """Notify that an order has been successfully placed."""
        raise NotImplementedError

    @abstractmethod
    def notify_order_cancelled(self, order: Order) -> None:
        """Notify that an order has been cancelled."""
        raise NotImplementedError