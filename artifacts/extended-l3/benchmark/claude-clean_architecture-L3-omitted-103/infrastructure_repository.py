"""In-memory repository implementations satisfying domain repository ports."""
from domain_repository import OrderRepository, ProductRepository


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of the OrderRepository port for demo/testing purposes."""

    def __init__(self):
        self._store = {}

    def save(self, order):
        self._store[order.id] = order
        return order

    def get_by_id(self, order_id):
        return self._store.get(order_id)


class InMemoryProductRepository(ProductRepository):
    """In-memory implementation of the ProductRepository port for demo/testing purposes."""

    def __init__(self):
        self._store = {}

    def seed(self, product):
        self._store[product.id] = product

    def get_by_id(self, product_id):
        return self._store.get(product_id)

    def save(self, product):
        self._store[product.id] = product
        return product