"""
Core-owned outbound port interfaces the adapters depend on.

properties: stateless
"""

from abc import ABC, abstractmethod


class OrderRepositoryPort(ABC):
    """
    Outbound port describing how orders are persisted.

    properties: stateless
    """

    @abstractmethod
    def save(self, order) -> None:
        """Persist the given order."""
        raise NotImplementedError

    @abstractmethod
    def find(self, order_id: str):
        """Return the order for the given id, or None."""
        raise NotImplementedError


class InventoryPort(ABC):
    """
    Outbound port describing how inventory is checked.

    properties: stateless
    """

    @abstractmethod
    def reserve(self, item: str, quantity: int) -> bool:
        """Attempt to reserve stock, returning True on success."""
        raise NotImplementedError