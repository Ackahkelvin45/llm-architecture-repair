"""Ports define the contracts the core needs from the outside world.

These are abstract interfaces: the domain depends on them, adapters
implement them. Both directions depend on the abstractions, not on
each other.
"""

from abc import ABC, abstractmethod

from core_order import Order


class OrderRepositoryPort(ABC):
    """Outbound port for persisting and locating orders."""

    @abstractmethod
    def save(self, order: Order) -> str:
        """Persist the order and return its assigned identifier."""

    @abstractmethod
    def get(self, order_id: str) -> Order:
        """Retrieve an order by identifier or raise KeyError."""


class DiscountGatewayPort(ABC):
    """Outbound port for a pricing/discount external service."""

    @abstractmethod
    def apply_discount(self, customer_id: str, total: float) -> float:
        """Return the payable total after any applicable discount."""


class NotificationPort(ABC):
    """Outbound port for telling a customer their order is placed."""

    @abstractmethod
    def order_placed(self, customer_id: str, order_id: str) -> None:
        """Notify the customer that the order was confirmed."""