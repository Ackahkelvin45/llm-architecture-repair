"""Interfaces required by the application layer, implemented by infrastructure.

These abstractions allow the application layer to depend only on
behaviour it needs, without knowing about concrete delivery mechanisms
such as email, SMS, or message queues.
"""
from abc import ABC, abstractmethod


class NotificationGateway(ABC):
    """Abstract gateway used to notify customers about order events."""

    @abstractmethod
    def notify_order_placed(self, customer_id: str, order_id: str, total: str) -> None:
        """Notify the customer that their order was placed successfully."""

    @abstractmethod
    def notify_order_cancelled(self, customer_id: str, order_id: str) -> None:
        """Notify the customer that their order was cancelled."""