from domain_repository import OrderRepository, ProductRepository
from infrastructure_store import InMemoryDataStore


class InMemoryOrderRepository(OrderRepository):
    """Concrete OrderRepository backed by an in-memory store."""

    def __init__(self, store: InMemoryDataStore):
        self._store = store

    def save(self, order):
        self._store.orders[order.order_id] = order

    def get(self, order_id):
        return self._store.orders.get(order_id)

    def list_by_customer(self, customer_id):
        return [o for o in self._store.orders.values() if o.customer_id == customer_id]


class InMemoryProductRepository(ProductRepository):
    """Concrete ProductRepository backed by an in-memory store."""

    def __init__(self, store: InMemoryDataStore):
        self._store = store

    def get(self, product_id):
        return self._store.products.get(product_id)

    def save(self, product):
        self._store.products[product.product_id] = product