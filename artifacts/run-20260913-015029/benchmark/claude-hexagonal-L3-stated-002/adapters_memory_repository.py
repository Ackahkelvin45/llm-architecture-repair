"""In-memory persistence adapter implementing the core repository interface."""

from core_repository import OrderRepositoryInterface


class InMemoryOrderRepository(OrderRepositoryInterface):
    """Stateful adapter that stores orders in an in-memory dictionary.

    Depends only on the core-defined OrderRepositoryInterface, not on ports.

    properties: stateful
    """

    def __init__(self):
        self._orders = {}

    def save(self, order) -> None:
        """Store the order keyed by its identifier."""
        self._orders[order.order_id] = order

    def get(self, order_id: str):
        """Return the order with the given id, or None."""
        return self._orders.get(order_id)

    def list_all(self):
        """Return a list of all stored orders."""
        return list(self._orders.values())