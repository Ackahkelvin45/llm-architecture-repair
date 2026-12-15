"""Repository ports (interfaces) defined by the domain layer."""

from abc import ABC, abstractmethod


class OrderRepository(ABC):
    """Port describing persistence operations for Order aggregates."""

    @abstractmethod
    def save(self, order):
        """Persists the given order."""
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id):
        """Retrieves an order by its identifier, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def next_identity(self):
        """Generates the next unique identifier for a new order."""
        raise NotImplementedError


class CustomerRepository(ABC):
    """Port describing lookup operations for Customer entities."""

    @abstractmethod
    def get(self, customer_id):
        """Retrieves a customer by its identifier, or None if not found."""
        raise NotImplementedError


class ProductRepository(ABC):
    """Port describing lookup and persistence operations for Product entities."""

    @abstractmethod
    def get(self, product_id):
        """Retrieves a product by its identifier, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, product):
        """Persists the given product."""
        raise NotImplementedError