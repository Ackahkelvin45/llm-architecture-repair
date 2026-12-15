"""Abstract repository interfaces (ports) owned by the domain layer.

Infrastructure implementations must conform to these contracts, keeping the
domain and application layers independent of persistence details.
"""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import Order, Product


class ProductRepository(ABC):
    """Port describing persistence operations for Product entities."""

    @abstractmethod
    def get(self, product_id: str) -> Optional[Product]:
        raise NotImplementedError

    @abstractmethod
    def save(self, product: Product) -> None:
        raise NotImplementedError


class OrderRepository(ABC):
    """Port describing persistence operations for Order aggregates."""

    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]:
        raise NotImplementedError

    @abstractmethod
    def save(self, order: Order) -> None:
        raise NotImplementedError

    @abstractmethod
    def next_identity(self) -> str:
        raise NotImplementedError