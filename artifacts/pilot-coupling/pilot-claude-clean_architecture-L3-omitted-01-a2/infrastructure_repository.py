from domain_repositories import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of OrderRepository, backed by a dictionary."""

    def __init__(self):
        self._store = {}

    def save(self, order) -> None:
        """Stores or overwrites the order under its order_id key."""
        self._store[order.order_id] = order

    def get_by_id(self, order_id: str):
        """Returns the stored order matching order_id, or None."""
        return self._store.get(order_id)

    def list_all(self) -> list:
        """Returns all orders currently held in memory."""
        return list(self._store.values())