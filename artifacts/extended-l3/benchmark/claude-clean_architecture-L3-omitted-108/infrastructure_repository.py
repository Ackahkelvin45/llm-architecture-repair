"""In-memory infrastructure implementations of the domain repository contracts."""
from domain_repository import ProductRepository, OrderRepository


class InMemoryProductRepository(ProductRepository):
    """Stores Product aggregates in a process-local dictionary."""

    def __init__(self):
        self._store = {}

    def get_by_id(self, product_id):
        return self._store.get(product_id)

    def save(self, product):
        self._store[product.product_id] = product


class InMemoryOrderRepository(OrderRepository):
    """Stores Order aggregates in a process-local dictionary."""

    def __init__(self):
        self._store = {}

    def get_by_id(self, order_id):
        return self._store.get(order_id)

    def save(self, order):
        self._store[order.order_id] = order

    def list_by_customer(self, customer_id):
        return [order for order in self._store.values() if order.customer_id == customer_id]