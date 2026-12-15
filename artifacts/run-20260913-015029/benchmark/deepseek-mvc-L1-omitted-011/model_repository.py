"""Persistence abstraction for orders.

Kept in-process for this example but hidden behind an interface so the
controller and service never depend on storage details.
"""

from model_order import Order


class OrderRepository:
    """Simple in-memory store for Order aggregates."""

    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}
        self._next_id = 1

    def next_id(self) -> str:
        """Return a fresh, unique order identifier."""
        order_id = f"ORD-{self._next_id:04d}"
        self._next_id += 1
        return order_id

    def save(self, order: Order) -> None:
        """Persist (or overwrite) an order by its id."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Order | None:
        """Fetch an order by id, or None when absent."""
        return self._orders.get(order_id)

    def list_all(self) -> list[Order]:
        """Return every stored order."""
        return list(self._orders.values())