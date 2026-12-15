"""Application-level ports for external systems.

These abstractions are defined by the application layer because it is
the application layer's use cases that need them, but they are
implemented by infrastructure adapters.
"""

from abc import ABC, abstractmethod


class PaymentGatewayPort(ABC):
    """Abstraction over an external payment processor."""

    @abstractmethod
    def charge(self, customer_id, amount) -> bool:
        """Attempt to charge the given customer the given Money amount."""


class NotificationPort(ABC):
    """Abstraction over an external notification mechanism."""

    @abstractmethod
    def notify_order_placed(self, order):
        """Notify interested parties that an order has been placed."""