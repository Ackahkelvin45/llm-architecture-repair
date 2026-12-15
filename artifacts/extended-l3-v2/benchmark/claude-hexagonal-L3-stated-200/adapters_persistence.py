"""Stateful driven adapter providing in-memory order persistence.

This adapter depends only on the core-defined repository interface and
never imports the ports layer, satisfying the stateful-adapter constraint.
"""

from core_interfaces import OrderRepositoryInterface


class InMemoryOrderRepository(OrderRepositoryInterface):
    """Stores orders in a process-local dictionary.

    properties: stateful
    """

    def __init__(self):
        self._store = {}

    def save(self, order):
        self._store[order.order_id] = order

    def find_by_id(self, order_id):
        return self._store.get(order_id)