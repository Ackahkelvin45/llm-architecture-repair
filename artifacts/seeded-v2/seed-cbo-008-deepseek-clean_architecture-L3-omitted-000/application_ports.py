"""Application ports (interfaces) that the application layer depends on.

These abstract contracts are implemented by the infrastructure layer, which
keeps the dependency direction pointing inward (Dependency Inversion).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import Order


class OrderRepository(ABC):
    """Persistence boundary for the Order aggregate."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order, inserting or updating as needed."""

    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]:
        """Return the order with the given id, or None if absent."""


class PaymentGateway(ABC):
    """Outbound boundary for charging a customer for an order."""

    @abstractmethod
    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        """Charge the customer and return a payment reference."""


class OrderNotifier(ABC):
    """Outbound boundary for telling the customer about their order."""

    @abstractmethod
    def order_confirmed(self, customer_id: str, order_id: str) -> None:
        """Notify the customer that an order was confirmed."""