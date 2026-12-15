"""Repository interface for persisting orders.

Defined as an abstract base class so collaborators depend on an abstraction,
not a concrete storage backend.
"""

from abc import ABC, abstractmethod
from typing import Optional
from model_order import Order


class OrderRepository(ABC):
    """Abstract persistence port for the Order aggregate."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order."""

    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]:
        """Return the order with the given id, or None if absent."""