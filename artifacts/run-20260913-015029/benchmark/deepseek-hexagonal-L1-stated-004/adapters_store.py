"""Driven adapters implementing the secondary ports.

In-memory persistence and console notification; both conform to the port
interfaces so the core is unaware of them.
"""

from ports_repository import OrderRepositoryPort, NotificationPort


class InMemoryOrderRepository(OrderRepositoryPort):
    """Adapter storing orders in a dictionary in memory."""

    def __init__(self) -> None:
        self._store = {}
        self._counter = 0

    def next_id(self) -> int:
        """Return a monotonically increasing order identifier."""
        self._counter += 1
        return self._counter

    def save(self, order) -> None:
        """Store the order keyed by its identifier."""
        self._store[order.order_id] = order

    def get(self, order_id: int):
        """Look up an order, returning None when absent."""
        return self._store.get(order_id)

    def list_all(self):
        """Return all stored orders."""
        return list(self._store.values())


class ConsoleNotificationAdapter(NotificationPort):
    """Adapter printing notifications to standard output."""

    def notify_customer(self, customer: str, message: str) -> None:
        """Print a formatted notification message."""
        print(f"[notify -> {customer}] {message}")