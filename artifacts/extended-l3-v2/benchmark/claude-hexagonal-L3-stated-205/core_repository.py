"""Core-defined repository interface for order persistence.

This interface lives in the core layer so that stateful adapters can
depend on it directly, without going through the ports layer.
"""

from abc import ABC, abstractmethod
from typing import Optional

from core_domain import Order


class OrderRepositoryInterface(ABC):
    """Abstract persistence contract for Order aggregates.

    Stateful adapters implement this interface directly, satisfying the
    rule that stateful adapters must depend on core-defined interfaces
    rather than the ports layer.
    """

    @abstractmethod
    def next_identity(self) -> str:
        """Generate a new unique order identifier."""
        raise NotImplementedError

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order."""
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]:
        """Retrieve an order by its identifier, or None if absent."""
        raise NotImplementedError