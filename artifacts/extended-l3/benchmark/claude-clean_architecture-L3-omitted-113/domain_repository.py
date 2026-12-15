"""Abstract repository interfaces defined by the domain layer."""

from abc import ABC, abstractmethod


class OrderRepository(ABC):
    """Abstract repository contract for persisting and retrieving orders."""

    @abstractmethod
    def save(self, order):
        """Persist the given order."""
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id):
        """Retrieve an order by its identifier, or None if not found."""
        raise NotImplementedError


class ProductRepository(ABC):
    """Abstract repository contract for retrieving and persisting products."""

    @abstractmethod
    def get_by_id(self, product_id):
        """Retrieve a product by its identifier, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, product):
        """Persist the given product."""
        raise NotImplementedError