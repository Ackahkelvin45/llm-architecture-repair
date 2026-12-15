"""Port describing persistence operations for orders."""
from abc import ABC, abstractmethod
from typing import List
from core_domain import Order


class OrderRepository(ABC):
    """Abstract repository port for storing and retrieving Order aggregates."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order."""

    @abstractmethod
    def get(self, order_id: str) -> Order:
        """Retrieve an order by its identifier."""

    @abstractmethod
    def list_all(self) -> List[Order]:
        """Return every stored order."""