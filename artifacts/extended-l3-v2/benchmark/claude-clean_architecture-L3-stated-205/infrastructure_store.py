from domain_repository import OrderRepositoryPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """In-memory persistence adapter implementing the OrderRepositoryPort interface."""

    def __init__(self):
        self._storage = {}
        self._counter = 0

    def next_identity(self):
        self._counter += 1
        return f"ORD-{self._counter:06d}"

    def save(self, order):
        self._storage[order.order_id] = order

    def get(self, order_id):
        return self._storage.get(order_id)