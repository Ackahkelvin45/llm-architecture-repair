"""Abstract repository interfaces defined by the domain layer.

Following the Dependency Rule of Clean Architecture, the domain defines
the contracts it needs; concrete implementations live in the
infrastructure layer and are injected at composition time.
"""
from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import Order, Product


class ProductRepository(ABC):
    """Abstract contract for persisting and retrieving products."""

    @abstractmethod
    def get(self, product_id: str) -> Optional[Product]:
        """Return the product with the given id, or None if absent."""

    @abstractmethod
    def save(self, product: Product) -> None:
        """Persist the given product, creating or updating as needed."""


class OrderRepository(ABC):
    """Abstract contract for persisting and retrieving orders."""

    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]:
        """Return the order with the given id, or None if absent."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order, creating or updating as needed."""

    @abstractmethod
    def next_identity(self) -> str:
        """Generate a new unique order identifier."""