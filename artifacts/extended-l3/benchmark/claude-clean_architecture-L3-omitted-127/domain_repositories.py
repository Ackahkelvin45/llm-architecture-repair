"""Abstract repository interfaces defined by the domain layer."""

from abc import ABC, abstractmethod


class OrderRepository(ABC):
    """Port describing persistence operations for Order aggregates."""

    @abstractmethod
    def save(self, order) -> None:
        """Persist an order (create or update)."""

    @abstractmethod
    def get_by_id(self, order_id: str):
        """Retrieve an order by its identifier."""

    @abstractmethod
    def list_by_customer(self, customer_id: str):
        """List all orders belonging to a given customer."""


class CustomerRepository(ABC):
    """Port describing persistence operations for Customer entities."""

    @abstractmethod
    def get_by_id(self, customer_id: str):
        """Retrieve a customer by its identifier."""