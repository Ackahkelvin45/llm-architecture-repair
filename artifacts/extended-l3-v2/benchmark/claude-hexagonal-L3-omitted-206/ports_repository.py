"""Repository port interfaces (driven ports) for orders and products."""

from abc import ABC, abstractmethod


class OrderRepositoryPort(ABC):
    """Abstract interface for persisting and retrieving orders."""

    @abstractmethod
    def save(self, order) -> None:
        """Persist a new order."""
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id: str):
        """Retrieve an order by its id, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def update(self, order) -> None:
        """Persist changes made to an existing order."""
        raise NotImplementedError


class ProductRepositoryPort(ABC):
    """Abstract interface for retrieving product information."""

    @abstractmethod
    def get_by_id(self, product_id: str):
        """Retrieve a product by id, or None if not found."""
        raise NotImplementedError