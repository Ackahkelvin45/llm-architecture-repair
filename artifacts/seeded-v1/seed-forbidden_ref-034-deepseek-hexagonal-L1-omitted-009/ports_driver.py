"""Driver (inbound) ports for the order placement feature.

The inbound port defines the use case surface that driving adapters
(HTTP handlers, CLIs, message consumers, etc.) may call.
"""

from abc import ABC, abstractmethod


class PlaceOrderUseCase(ABC):
    """Inbound port exposing the order placement use case."""

    @abstractmethod
    def place_order(self, order_id: str, customer_id: str, items):
        """Place an order from the given payload and return the result."""
        raise NotImplementedError