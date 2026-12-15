from domain_repository import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of the OrderRepository port, backed by a plain dict."""

    def __init__(self):
        self._storage = {}

    def save(self, order):
        self._storage[order.order_id] = order

    def get_by_id(self, order_id):
        return self._storage.get(order_id)

    def list_by_customer(self, customer_id):
        return [order for order in self._storage.values() if order.customer_id == customer_id]