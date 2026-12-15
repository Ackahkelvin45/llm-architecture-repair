"""In-memory implementations of the domain repository ports.

These adapters fulfil the persistence contracts declared in
domain_repository.py without requiring any external database.
"""

import itertools
from typing import Dict, Optional

from domain_entity import Order, Product
from domain_repository import OrderRepository, ProductRepository


class InMemoryProductRepository(ProductRepository):
    """Stores Product entities in a process-local dictionary."""

    def __init__(self):
        self._storage: Dict[str, Product] = {}

    def get(self, product_id: str) -> Optional[Product]:
        return self._storage.get(product_id)

    def save(self, product: Product) -> None:
        self._storage[product.product_id] = product

    def seed(self, products) -> None:
        for product in products:
            self.save(product)


class InMemoryOrderRepository(OrderRepository):
    """Stores Order aggregates in a process-local dictionary."""

    def __init__(self):
        self._storage: Dict[str, Order] = {}
        self._counter = itertools.count(1)

    def get(self, order_id: str) -> Optional[Order]:
        return self._storage.get(order_id)

    def save(self, order: Order) -> None:
        self._storage[order.order_id] = order

    def next_identity(self) -> str:
        return f"ORD-{next(self._counter):06d}"