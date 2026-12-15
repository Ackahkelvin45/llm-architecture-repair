"""Driven (outbound) ports for the order placement feature.

These abstract interfaces describe what the core domain needs from the
outside world. They are defined by the domain, and implemented by adapters.
"""

from abc import ABC, abstractmethod


class InventoryPort(ABC):
    """Port describing stock operations the domain requires."""

    @abstractmethod
    def get_available_quantity(self, sku: str) -> int:
        """Return the number of units currently available for ``sku``."""
        raise NotImplementedError

    @abstractmethod
    def reserve_stock(self, sku: str, quantity: int) -> None:
        """Reserve ``quantity`` units of ``sku`` for a pending order."""
        raise NotImplementedError


class OrderRepositoryPort(ABC):
    """Port describing order persistence operations the domain requires."""

    @abstractmethod
    def save(self, order) -> None:
        """Persist the given order aggregate."""
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, order_id: str):
        """Return the stored order for ``order_id`` or ``None``."""
        raise NotImplementedError