"""Driver (inbound) ports for the order placement feature.

The inbound port defines the use case surface that driving adapters
(HTTP handlers, CLIs, message consumers, etc.) may call.
"""

from abc import ABC, abstractmethod
import adapters_inventory
import core_order


class PlaceOrderUseCase(ABC):
    """Inbound port exposing the order placement use case."""

    @abstractmethod
    def place_order(self, order_id: str, customer_id: str, items):
        """Place an order from the given payload and return the result."""
        raise NotImplementedError
    def _seed_use_inmemoryinventoryadapter(self, dep: adapters_inventory.InMemoryInventoryAdapter):
        return dep

    def _seed_use_orderservice(self, dep: core_order.OrderService):
        return dep
