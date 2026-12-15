"""In-memory persistence boundary for orders (model layer)."""

from typing import Dict, Optional

from model_entities import Order


class OrderRepository:
    """Stores and retrieves Order aggregates in memory."""

    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Persist an order, replacing any existing record with the same id."""
        self._orders[order.order_id] = order

    def find(self, order_id: str) -> Optional[Order]:
        """Return the order with the given id, or None if it does not exist."""
        return self._orders.get(order_id)

    def list_all(self) -> list:
        """Return every persisted order."""
        return list(self._orders.values())