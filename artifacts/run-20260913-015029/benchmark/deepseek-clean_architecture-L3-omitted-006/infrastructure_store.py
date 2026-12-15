"""Infrastructure layer: in-memory implementations of the application ports."""

from typing import Dict, Optional

from application_service import InventoryGateway, OrderRepository
from domain_entity import Order


class InMemoryOrderRepository(OrderRepository):
    """A simple in-memory order repository implementing the port."""

    def __init__(self) -> None:
        """Initialise an empty order store."""
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Persist an order in the in-memory dictionary."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        """Return an order by id, or None when absent."""
        return self._orders.get(order_id)


class InMemoryInventoryGateway(InventoryGateway):
    """A simple in-memory inventory implementing the stock port."""

    def __init__(self, stock: Optional[Dict[str, int]] = None) -> None:
        """Initialise inventory from an optional sku -> quantity mapping."""
        self._stock: Dict[str, int] = dict(stock or {})

    def has_stock(self, sku: str, quantity: int) -> bool:
        """Report whether enough stock is present for the sku."""
        return self._stock.get(sku, 0) >= quantity

    def reserve(self, sku: str, quantity: int) -> None:
        """Reduce available stock by the reserved quantity."""
        if not self.has_stock(sku, quantity):
            raise ValueError(f"cannot reserve {quantity} of {sku}")
        self._stock[sku] -= quantity