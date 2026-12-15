from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    """Port describing an external payment-processing capability."""

    @abstractmethod
    def charge(self, customer_id, amount):
        ...


class NotificationService(ABC):
    """Port describing a capability to notify customers of order events."""

    @abstractmethod
    def notify(self, customer_id, message):
        ...