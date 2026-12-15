"""Stateful persistence adapter for orders.

This adapter depends only on the core-defined repository interface,
never on the separate ports package, satisfying the stateful-adapter rule.
"""

from core_ports import OrderRepositoryInterface


class InMemoryOrderRepository(OrderRepositoryInterface):
    """Keeps placed orders in a process-local dictionary.

    properties: stateful
    """

    def __init__(self):
        self._store = {}

    def save(self, order):
        self._store[order.order_id] = order

    def find_by_id(self, order_id):
        return self._store.get(order_id)

    def count(self):
        return len(self._store)