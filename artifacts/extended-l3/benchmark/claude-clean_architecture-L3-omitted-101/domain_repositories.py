"""Abstract repository interfaces defined by the domain layer.

Following the Dependency Inversion Principle, the domain declares the
contracts it needs; the infrastructure layer supplies concrete
implementations.
"""

from abc import ABC, abstractmethod


class ProductRepository(ABC):
    """Contract for persisting and retrieving Product entities."""

    @abstractmethod
    def get_by_id(self, product_id: str):
        raise NotImplementedError

    @abstractmethod
    def save(self, product) -> None:
        raise NotImplementedError


class CustomerRepository(ABC):
    """Contract for retrieving Customer entities."""

    @abstractmethod
    def get_by_id(self, customer_id: str):
        raise NotImplementedError


class OrderRepository(ABC):
    """Contract for persisting and retrieving Order entities."""

    @abstractmethod
    def save(self, order) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id: str):
        raise NotImplementedError

    @abstractmethod
    def list_by_customer(self, customer_id: str):
        raise NotImplementedError