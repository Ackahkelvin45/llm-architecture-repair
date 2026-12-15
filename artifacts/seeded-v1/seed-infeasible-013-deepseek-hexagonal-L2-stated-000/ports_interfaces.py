"""Ports of the hexagon.

Ports declare the protocols the outside world must satisfy. They import
nothing from core or adapters so that any adapter can be plugged in.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class StockReserver(Protocol):
    """Driven port: reserve stock for a sku.

    properties: stateless
    """

    def reserve(self, sku: str, quantity: int) -> bool:
        """Reserve quantity of sku, returning True on success."""
        ...


@runtime_checkable
class CustomerNotifier(Protocol):
    """Driven port: deliver messages to a customer.

    properties: stateless
    """

    def notify(self, customer_id: str, message: str) -> None:
        """Send a message to the given customer."""
        ...


@runtime_checkable
class IdGenerator(Protocol):
    """Driven port: generate unique identifiers.

    properties: stateless
    """

    def new_id(self) -> str:
        """Return a fresh unique identifier."""
        ...