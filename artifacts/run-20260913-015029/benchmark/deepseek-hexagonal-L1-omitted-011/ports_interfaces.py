"""Ports (interfaces) that the hexagonal core defines for its adapters.

The core depends only on these abstractions, never on concrete adapters.
"""

from typing import Protocol

from core_entities import Order


class OrderRepositoryPort(Protocol):
    """Driven port for persisting and loading orders."""

    def save(self, order: Order) -> None:
        """Persist the given order."""
        ...

    def find_by_id(self, order_id: str) -> Order | None:
        """Return the order with the given id, or None if absent."""
        ...


class PaymentGatewayPort(Protocol):
    """Driven port for charging a customer."""

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        """Charge the customer and return a payment reference."""
        ...


class NotificationPort(Protocol):
    """Driven port for notifying a customer about an order."""
    def notify_order_placed(self, customer_id: str, order_id: str) -> None:
        """Notify the customer that their order has been placed."""
        ...