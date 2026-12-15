from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    """Abstract application port used to charge a customer for an order total."""

    @abstractmethod
    def charge(self, customer_id, amount) -> bool:
        raise NotImplementedError


class NotificationService(ABC):
    """Abstract application port used to notify customers about order events."""

    @abstractmethod
    def notify(self, customer_id, message):
        raise NotImplementedError