"""In-memory persistence for orders."""


class OrderRepository:
    """Stores and retrieves orders keyed by their identifier."""

    def __init__(self):
        """Initialise an empty in-memory store."""
        self._orders = {}

    def save(self, order):
        """Persist an order, overwriting any existing entry with the same id."""
        self._orders[order.order_id] = order

    def get(self, order_id):
        """Return the order with the given id or None when absent."""
        return self._orders.get(order_id)

    def all(self):
        """Return every stored order as a list."""
        return list(self._orders.values())