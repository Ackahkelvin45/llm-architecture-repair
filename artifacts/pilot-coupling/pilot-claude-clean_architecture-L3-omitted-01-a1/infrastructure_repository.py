"""In-memory infrastructure implementations of domain repository interfaces."""

from domain_repositories import OrderRepository, StockRepository
from domain_exceptions import InsufficientStockError


class InMemoryOrderRepository(OrderRepository):
    """Stores Order aggregates in a process-local dictionary."""

    def __init__(self):
        self._storage = {}

    def save(self, order):
        """Persist the order keyed by its order_id."""
        self._storage[order.order_id] = order

    def get_by_id(self, order_id: str):
        """Look up an order by id, returning None when missing."""
        return self._storage.get(order_id)

    def list_by_customer(self, customer_id: str):
        """Return all stored orders for the given customer."""
        return [o for o in self._storage.values() if o.customer_id == customer_id]


class InMemoryStockRepository(StockRepository):
    """Tracks product stock levels in memory."""

    def __init__(self, initial_stock: dict):
        self._stock = dict(initial_stock)

    def get_stock(self, product_id: str) -> int:
        """Return current stock for a product, defaulting to zero."""
        return self._stock.get(product_id, 0)

    def reserve(self, product_id: str, quantity: int):
        """Decrease stock for a product, raising if insufficient."""
        current = self._stock.get(product_id, 0)
        if current < quantity:
            raise InsufficientStockError(f"Cannot reserve {quantity} of {product_id}")
        self._stock[product_id] = current - quantity