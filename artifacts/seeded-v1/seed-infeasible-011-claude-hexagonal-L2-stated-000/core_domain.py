"""core_domain.py"""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class OrderItem:
    """Represents a single line item within an order."""
    product_id: str
    quantity: int
    unit_price: float


@dataclass
class Order:
    """
    Domain entity representing a customer order.

    properties: entity
    """
    order_id: str
    customer_id: str
    items: list

    def total(self):
        return sum(i.quantity * i.unit_price for i in self.items)


class OrderRepository(ABC):
    """
    Core-defined output port (interface) for order persistence.

    Adapters that need persistence capabilities implement this interface
    directly. It lives in the core layer so that stateful adapters can
    depend on it without reaching into the separate ports layer.
    """

    @abstractmethod
    def save(self, order):
        ...

    @abstractmethod
    def get(self, order_id):
        ...

    @abstractmethod
    def list_all(self):
        ...


class OrderNotFoundError(Exception):
    """Raised when an order cannot be located in the repository."""
    pass