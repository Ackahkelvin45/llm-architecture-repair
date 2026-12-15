"""Persistence abstraction for orders, used by the service layer."""


class OrderRepository:
    """In-memory store that persists orders by identifier."""

    def __init__(self):
        """Initialise the empty backing store."""
        self._storage = {}

    def save(self, order):
        """Persist an order, replacing any existing one with the same id."""
        self._storage[order.order_id] = order
        return order

    def get(self, order_id):
        """Return the stored order for an id, or None if absent."""
        return self._storage.get(order_id)

    def list_all(self):
        """Return every stored order as a list."""
        return list(self._storage.values())