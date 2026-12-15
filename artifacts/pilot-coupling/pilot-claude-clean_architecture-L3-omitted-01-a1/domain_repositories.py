"""Abstract repository interfaces defining persistence contracts for the domain."""

from abc import ABC, abstractmethod


class OrderRepository(ABC):
    """Contract for persisting and retrieving Order aggregates."""

    @abstractmethod
    def save(self, order):
        """Persist the given order."""
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id: str):
        """Retrieve an order by its identifier, or None if absent."""
        raise NotImplementedError

    @abstractmethod
    def list_by_customer(self, customer_id: str):
        """Retrieve all orders belonging to a given customer."""
        raise NotImplementedError


class StockRepository(ABC):
    """Contract for checking and reserving product stock levels."""

    @abstractmethod
    def get_stock(self, product_id: str) -> int:
        """Return the available stock for a product."""
        raise NotImplementedError

    @abstractmethod
    def reserve(self, product_id: str, quantity: int):
        """Reserve the given quantity of a product, reducing stock."""
        raise NotImplementedError