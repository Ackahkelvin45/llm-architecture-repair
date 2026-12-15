"""In-memory adapters implementing the repository ports."""

from ports_repository import OrderRepositoryPort, ProductRepositoryPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """Stores orders in a plain Python dict, simulating persistence."""

    def __init__(self):
        self._orders = {}

    def save(self, order) -> None:
        """Store a new order keyed by its order_id."""
        self._orders[order.order_id] = order

    def get_by_id(self, order_id: str):
        """Look up an order by id, returning None if absent."""
        return self._orders.get(order_id)

    def update(self, order) -> None:
        """Overwrite the stored order with its updated state."""
        self._orders[order.order_id] = order


class InMemoryProductRepository(ProductRepositoryPort):
    """Stores products in a plain Python dict, simulating a catalog."""

    def __init__(self, products=None):
        self._products = products or {}

    def get_by_id(self, product_id: str):
        """Look up a product by id, returning None if absent."""
        return self._products.get(product_id)

    def add_product(self, product) -> None:
        """Helper to seed the in-memory catalog with a product."""
        self._products[product.product_id] = product