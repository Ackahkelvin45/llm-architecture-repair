"""Infrastructure layer: in-memory persistence adapter for orders."""
from __future__ import annotations

from typing import Dict, List, Optional

from domain_entity import Order


class OrderRepository:
    """A simple in-memory store that persists Order aggregates."""

    def __init__(self) -> None:
        """Initialise an empty order table."""
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Insert or replace an order aggregate by its identifier."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        """Fetch a single order by identifier, or None when absent."""
        return self._orders.get(order_id)

    def find_by_customer(self, customer_id: str) -> List[Order]:
        """Return every order belonging to the given customer."""
        return [order for order in self._orders.values() if order.customer_id == customer_id]