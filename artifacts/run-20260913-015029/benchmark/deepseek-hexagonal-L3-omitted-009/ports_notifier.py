"""Notifier port declared by the core.

The core emits domain events through this port; concrete adapters decide
whether that means email, a message queue, or simply a log line.
"""

from abc import ABC, abstractmethod


class OrderNotifierPort(ABC):
    """Abstract port for announcing order related events."""

    @abstractmethod
    def order_placed(self, reference: str, total_quantity: int) -> None:
        """Handle the event that an order has been placed."""
        raise NotImplementedError