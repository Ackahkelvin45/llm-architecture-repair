from typing import Dict, Optional

from application_ports import OrderRepositoryPort, ProductRepositoryPort
from domain_entity import Order, Product


class InMemoryOrderRepository(OrderRepositoryPort):
    """In-memory implementation of the order repository port, backed by a dict."""

    def __init__(self):
        self._store: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._store[order.order_id] = order

    def get_by_id(self, order_id: str) -> Optional[Order]:
        return self._store.get(order_id)


class InMemoryProductRepository(ProductRepositoryPort):
    """In-memory implementation of the product repository port, backed by a dict catalog."""

    def __init__(self, catalog: Optional[Dict[str, Product]] = None):
        self._catalog: Dict[str, Product] = catalog or {}

    def add_product(self, product: Product) -> None:
        self._catalog[product.product_id] = product

    def get_by_id(self, product_id: str) -> Optional[Product]:
        return self._catalog.get(product_id)