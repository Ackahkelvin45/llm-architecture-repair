from core_repository import OrderRepositoryInterface


class InMemoryOrderRepository(OrderRepositoryInterface):
    """Stateful adapter that stores orders in an in-memory dictionary.

    Depends only on the core-defined repository interface, never on the
    ports layer, satisfying the stateful adapter isolation rule.

    properties: stateful
    """

    def __init__(self):
        self._store = {}

    def save(self, order):
        self._store[order.order_id] = order

    def find_by_id(self, order_id):
        return self._store.get(order_id)

    def list_all(self):
        return list(self._store.values())