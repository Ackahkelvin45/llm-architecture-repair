from application_ports import OrderRepositoryPort
from domain_exceptions import OrderNotFoundError


class InMemoryOrderRepository(OrderRepositoryPort):
    """In-memory implementation of the order repository port, useful for tests and demos."""

    def __init__(self):
        self._orders = {}

    def save(self, order):
        self._orders[order.order_id] = order

    def get_by_id(self, order_id):
        order = self._orders.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return order

    def list_all(self):
        return list(self._orders.values())