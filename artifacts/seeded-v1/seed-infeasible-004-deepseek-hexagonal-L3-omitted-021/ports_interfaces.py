"""Inbound and outbound port definitions.

Ports are expressed as abstract base classes describing the contracts
that adapters must fulfil.
"""

from abc import ABC, abstractmethod
import core_entity


class OrderRepositoryPort(ABC):
    """Outbound port for persisting orders."""

    @abstractmethod
    def save(self, order, total: float) -> None:
        """Persist an order together with its computed total."""

    @abstractmethod
    def get(self, order_id: str):
        """Fetch a stored order by id, or None if absent."""


class InventoryPort(ABC):
    """Outbound port for stock checks and reservations."""

    @abstractmethod
    def is_available(self, sku: str, quantity: int) -> bool:
        """Return True if the requested quantity is in stock."""

    @abstractmethod
    def reserve(self, sku: str, quantity: int) -> None:
        """Reserve the given quantity of stock."""


class PricingPort(ABC):
    """Outbound port for looking up prices."""

    @abstractmethod
    def unit_price(self, sku: str) -> float:
        """Return the unit price for a sku."""


class PlaceOrderUseCasePort(ABC):
    """Inbound port describing how the outside world places orders."""

    @abstractmethod
    def place_order(self, order_id: str, sku: str, quantity: int):
        """Execute the place-order use case."""


_SEED_REF = core_entity.Order
