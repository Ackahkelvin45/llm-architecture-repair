"""Driven adapter providing in-memory order persistence.

Implements the ``OrderRepositoryPort`` using a simple dictionary so the
application can run without an external database.
"""

from ports_driven import OrderRepositoryPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """A dictionary-backed implementation of the order repository port."""

    def __init__(self) -> None:
        self._orders = {}

    def save(self, order) -> None:
        """Store the order keyed by its identifier."""
        self._orders[order.order_id] = order

    def find_by_id(self, order_id: str):
        """Retrieve a stored order by identifier."""
        return self._orders.get(order_id)