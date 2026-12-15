import itertools
from ports_order_repository import OrderRepositoryPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """Driven adapter that persists orders in an in-process dictionary."""

    def __init__(self):
        self._orders = {}
        self._counter = itertools.count(1)

    def next_identity(self):
        return f"ORD-{next(self._counter):05d}"

    def save(self, order):
        self._orders[order.order_id] = order

    def find_by_id(self, order_id):
        return self._orders.get(order_id)