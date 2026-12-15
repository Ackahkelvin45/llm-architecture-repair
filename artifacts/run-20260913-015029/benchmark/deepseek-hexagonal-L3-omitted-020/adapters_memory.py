"""Driven adapters implementing the persistence and catalog ports."""

from typing import Dict, List

from core_models import Product, Order
from ports_interfaces import ProductCatalogPort, OrderRepositoryPort


class InMemoryProductCatalog(ProductCatalogPort):
    """A driven adapter providing a fixed in-memory product catalog."""

    def __init__(self, products: List[Product]) -> None:
        self._products: Dict[str, Product] = {
            p.product_id: p for p in products
        }

    def find_product(self, product_id: str) -> Product:
        """Return a product by id or raise LookupError."""
        try:
            return self._products[product_id]
        except KeyError:
            raise LookupError(f"Unknown product: {product_id}")


class InMemoryOrderRepository(OrderRepositoryPort):
    """A driven adapter storing orders in a dictionary."""

    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        """Persist an order keyed by its id."""
        self._orders[order.order_id] = order

    def find_by_id(self, order_id: str) -> Order:
        """Return an order by id or raise LookupError."""
        try:
            return self._orders[order_id]
        except KeyError:
            raise LookupError(f"Unknown order: {order_id}")

    def list_all(self) -> List[Order]:
        """Return every stored order."""
        return list(self._orders.values())