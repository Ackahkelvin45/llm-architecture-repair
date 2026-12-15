from domain_repository import OrderRepositoryInterface, ProductRepositoryInterface
from infrastructure_store import InMemoryDataStore


class InMemoryOrderRepository(OrderRepositoryInterface):
    """Concrete order repository backed by an in-memory data store."""

    def __init__(self, store: InMemoryDataStore = None):
        self._store = store or InMemoryDataStore()

    def save(self, order):
        self._store.save(order.order_id, order)

    def get_by_id(self, order_id):
        return self._store.get(order_id)


class InMemoryProductRepository(ProductRepositoryInterface):
    """Concrete product repository backed by an in-memory data store."""

    def __init__(self, store: InMemoryDataStore = None):
        self._store = store or InMemoryDataStore()

    def save(self, product):
        self._store.save(product.product_id, product)

    def get_by_id(self, product_id):
        return self._store.get(product_id)