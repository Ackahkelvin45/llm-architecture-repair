"""Core-defined output port: abstract repository interface for orders.

The core layer owns this interface. Adapters implement it directly without
going through the ports layer.
"""
from abc import ABC, abstractmethod
from typing import Optional, List

from core_domain import Order


class OrderRepository(ABC):
    """Abstract repository interface owned by the core, implemented by adapters.

    properties: interface
    """

    @abstractmethod
    def save(self, order: Order) -> None:
        ...

    @abstractmethod
    def get(self, order_id: int) -> Optional[Order]:
        ...

    @abstractmethod
    def list_all(self) -> List[Order]:
        ...


class OrderNotFoundError(Exception):
    """Raised when an order cannot be located in the repository."""
    pass