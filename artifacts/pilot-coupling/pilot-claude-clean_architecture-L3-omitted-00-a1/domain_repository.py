"""Repository interfaces (ports) that the domain expects to be fulfilled
by outer layers, following the Dependency Inversion Principle."""

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import Order


class OrderRepository(ABC):
    """Abstract contract for persisting and retrieving Order aggregates."""

    @abstractmethod
    def next_id(self) -> str:
        """Generate a new unique identifier for an Order."""
        raise NotImplementedError

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order, creating or updating it."""
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id: str) -> Optional[Order]:
        """Retrieve an order by its identifier, or None if not found."""
        raise NotImplementedError