"""In-memory infrastructure implementations of domain repositories.

These classes fulfil the repository contracts declared in the domain
layer using simple in-process dictionaries, standing in for a real
database technology.
"""
import itertools
from typing import Dict, Optional

from domain_entity import Order, Product
from domain_repository import OrderRepository, ProductRepository


class InMemoryProductRepository(ProductRepository):
    """Stores products in a process-local dictionary."""

    def __init__(self):
        self._store: Dict[str, Product] = {}

    def get(self, product_id: str) -> Optional[Product]:
        return self._store.get(product_id)

    def save(self, product: Product) -> None:
        self._store[product.product_id] = product


class InMemoryOrderRepository(OrderRepository):
    """Stores orders in a process-local dictionary and generates ids."""

    def __init__(self):
        self._store: Dict[str, Order] = {}
        self._counter = itertools.count(1)

    def get(self, order_id: str) -> Optional[Order]:
        return self._store.get(order_id)

    def save(self, order: Order) -> None:
        self._store[order.order_id] = order

    def next_identity(self) -> str:
        return f"ORD-{next(self._counter):05d}"