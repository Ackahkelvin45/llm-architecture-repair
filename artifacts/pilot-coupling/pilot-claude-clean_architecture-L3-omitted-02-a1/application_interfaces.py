"""Application-level ports for external services (payment, notification).

These are defined in the application layer because they represent
capabilities the use cases need, but their concrete implementation belongs
to infrastructure.
"""

from abc import ABC, abstractmethod

from domain_value_objects import Money


class PaymentGateway(ABC):
    """Port for charging a customer for an order total."""

    @abstractmethod
    def charge(self, customer_id: str, amount: Money) -> str:
        """Attempt to charge the customer; returns a transaction id."""
        raise NotImplementedError


class NotificationService(ABC):
    """Port for notifying customers about order events."""

    @abstractmethod
    def notify_order_placed(self, customer_id: str, order_id: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def notify_order_cancelled(self, customer_id: str, order_id: str) -> None:
        raise NotImplementedError