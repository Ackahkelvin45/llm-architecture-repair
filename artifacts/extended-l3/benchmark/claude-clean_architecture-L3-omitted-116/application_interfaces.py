from abc import ABC, abstractmethod


class PaymentGatewayPort(ABC):
    """Application-level port describing payment processing capability."""

    @abstractmethod
    def charge(self, customer_id, amount):
        ...


class NotificationPort(ABC):
    """Application-level port describing notification capability."""

    @abstractmethod
    def notify_order_confirmed(self, customer_id, order_id):
        ...