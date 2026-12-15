from abc import ABC, abstractmethod

from domain_value_objects import Money


class PaymentGatewayInterface(ABC):
    """Abstract contract for a payment processing service used by the application layer."""

    @abstractmethod
    def charge(self, customer_id: str, amount: Money) -> bool:
        ...


class NotificationServiceInterface(ABC):
    """Abstract contract for sending notifications about order lifecycle events."""

    @abstractmethod
    def notify_order_placed(self, customer_id: str, order_id: str) -> None:
        ...

    @abstractmethod
    def notify_order_paid(self, customer_id: str, order_id: str) -> None:
        ...