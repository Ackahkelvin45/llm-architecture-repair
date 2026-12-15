"""Ports required by the application layer and implemented by infrastructure."""
from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    """Abstract port for charging payments, implemented by infrastructure."""

    @abstractmethod
    def charge(self, customer_id, amount, currency):
        ...


class NotificationService(ABC):
    """Abstract port for sending customer notifications."""

    @abstractmethod
    def notify(self, customer_id, message):
        ...