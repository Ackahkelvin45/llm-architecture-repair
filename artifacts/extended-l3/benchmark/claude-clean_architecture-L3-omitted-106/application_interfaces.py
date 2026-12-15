from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    """Port describing the ability to charge a customer for an amount."""

    @abstractmethod
    def charge(self, customer, amount):
        ...


class NotificationService(ABC):
    """Port describing the ability to notify a customer about order events."""

    @abstractmethod
    def notify_order_placed(self, customer, order):
        ...