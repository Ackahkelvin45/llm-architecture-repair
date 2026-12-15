from abc import ABC, abstractmethod


class OrderRepository(ABC):
    """Abstract repository interface defining persistence operations for Order aggregates."""

    @abstractmethod
    def save(self, order) -> None:
        """Persists the given order, creating or updating it as necessary."""
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id: str):
        """Retrieves an order by its identifier, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> list:
        """Returns a list of all persisted orders."""
        raise NotImplementedError