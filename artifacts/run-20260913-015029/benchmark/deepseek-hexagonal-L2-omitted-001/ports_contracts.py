"""Ports (interfaces) that the core application uses to talk to the outside world."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from core_entity import Order


class OrderRepository(ABC):
    """Outbound port for persisting and retrieving orders."""

    @abstractmethod
    def next_id(self) -> str:
        """Return a new unique identifier for an order."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order, inserting or updating as needed."""

    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]:
        """Load an order by id, returning None when it does not exist."""


class PaymentGateway(ABC):
    """Outbound port abstracting an external payment provider."""

    @abstractmethod
    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        """Charge the customer and return a provider payment reference."""


class OrderNotifier(ABC):
    """Outbound port for notifying interested parties about order events."""

    @abstractmethod
    def order_placed(self, order: Order, payment_reference: str) -> None:
        """Notify that an order has been placed and paid for."""