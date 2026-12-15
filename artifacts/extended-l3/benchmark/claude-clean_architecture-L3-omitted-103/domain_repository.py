"""Abstract persistence ports (interfaces) owned by the domain layer."""
from abc import ABC, abstractmethod


class OrderRepository(ABC):
    """Abstract persistence port for Order aggregates."""

    @abstractmethod
    def save(self, order):
        ...

    @abstractmethod
    def get_by_id(self, order_id):
        ...


class ProductRepository(ABC):
    """Abstract persistence port for Product entities."""

    @abstractmethod
    def get_by_id(self, product_id):
        ...

    @abstractmethod
    def save(self, product):
        ...