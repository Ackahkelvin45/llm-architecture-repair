"""Outbound port describing how the core persists and retrieves orders."""

from abc import ABC, abstractmethod


class OrderRepositoryPort(ABC):
    """Port defining persistence operations required by the core."""

    @abstractmethod
    def save(self, order):
        """Persist (create or update) an order."""
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id):
        """Retrieve an order by id, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def list_by_customer(self, customer_id):
        """Return all orders belonging to a given customer."""
        raise NotImplementedError