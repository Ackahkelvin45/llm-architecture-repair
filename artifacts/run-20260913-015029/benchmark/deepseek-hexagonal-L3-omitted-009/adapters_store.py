"""Driven adapter that implements the repository port in memory.

This module belongs on the outside of the hexagon: it adapts the core's
repository port to a concrete storage mechanism.
"""

from typing import Dict

from core_entity import Order
from ports_repository import OrderRepositoryPort


class InMemoryOrderRepositoryAdapter(OrderRepositoryPort):
    """A dictionary backed implementation of OrderRepositoryPort."""

    def __init__(self) -> None:
        self._store: Dict[str, Order] = {}

    def save(self, order: Order) -> Order:
        """Store the order, replacing any existing one with that reference."""
        self._store[order.reference] = order
        return order

    def get(self, reference: str) -> Order:
        """Retrieve an order by reference, raising KeyError if missing."""
        if reference not in self._store:
            raise KeyError(f"No order with reference {reference}")
        return self._store[reference]

    def all(self) -> list:
        """Return all stored orders as a list."""
        return list(self._store.values())


class ConsoleOrderNotifierAdapter(OrderNotifierPort):
    """A notifier adapter that writes events to standard output."""

    def __init__(self, stream=None) -> None:
        import sys

        self._stream = stream or sys.stdout

    def order_placed(self, reference: str, total_quantity: int) -> None:
        """Print a human readable confirmation of the placed order."""
        print(
            f"[notification] order {reference} placed "
            f"with {total_quantity} unit(s)",
            file=self._stream,
        )