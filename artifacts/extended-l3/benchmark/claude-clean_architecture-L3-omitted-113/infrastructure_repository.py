"""In-memory infrastructure implementations of the domain repository interfaces."""

from domain_repository import OrderRepository, ProductRepository


class InMemoryOrderRepository(OrderRepository):
    """In-memory implementation of OrderRepository suitable for demos and tests."""

    def __init__(self):
        self._orders = {}

    def save(self, order):
        self._orders[order.order_id] = order

    def get_by_id(self, order_id):
        return self._orders.get(order_id)


class InMemoryProductRepository(ProductRepository):
    """In-memory implementation of ProductRepository suitable for demos and tests."""

    def __init__(self):
        self._products = {}

    def save(self, product):
        self._products[product.product_id] = product

    def get_by_id(self, product_id):
        return self._products.get(product_id)

    def seed(self, products):
        """Populate the repository with an initial collection of products."""
        for product in products:
            self._products[product.product_id] = product