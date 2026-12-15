"""Domain layer: repository port for order persistence."""
from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import Order


class OrderRepository(ABC):
    """Abstract persistence port for Order aggregates."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist an order aggregate."""

    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]:
        """Retrieve an order by id, returning None when absent."""