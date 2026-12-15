"""Ports describing the persistence operations required by the core. These
are abstract contracts; concrete implementations live in the adapters
layer."""

from abc import ABC, abstractmethod
from typing import Optional, List
from core_domain import Product, Order, Customer


class ProductRepository(ABC):
    """Port describing persistence operations for products."""

    @abstractmethod
    def get_by_id(self, product_id: str) -> Optional[Product]:
        """Retrieve a product by its identifier, or None if not found."""

    @abstractmethod
    def save(self, product: Product) -> None:
        """Persist the given product."""


class OrderRepository(ABC):
    """Port describing persistence operations for orders."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order."""

    @abstractmethod
    def get_by_id(self, order_id: str) -> Optional[Order]:
        """Retrieve an order by its identifier, or None if not found."""

    @abstractmethod
    def list_all(self) -> List[Order]:
        """Return all stored orders."""


class CustomerRepository(ABC):
    """Port describing persistence operations for customers."""

    @abstractmethod
    def get_by_id(self, customer_id: str) -> Optional[Customer]:
        """Retrieve a customer by its identifier, or None if not found."""