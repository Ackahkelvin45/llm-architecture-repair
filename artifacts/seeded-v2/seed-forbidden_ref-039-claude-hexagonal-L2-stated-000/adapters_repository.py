"""adapters_repository.py"""
from core_domain import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """
    Stateful adapter storing orders in an in-memory dictionary.

    Implements the core-defined OrderRepository interface directly and does
    not depend on the ports layer at all, satisfying the constraint that
    stateful adapters rely only on core-defined interfaces.

    properties: stateful
    """

    def __init__(self):
        self._orders = {}

    def save(self, order):
        self._orders[order.order_id] = order

    def get(self, order_id):
        return self._orders.get(order_id)

    def list_all(self):
        return list(self._orders.values())