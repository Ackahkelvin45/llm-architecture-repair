"""Driven adapters implementing the secondary ports.

In-memory persistence and console notification; both conform to the port
interfaces so the core is unaware of them.
"""

from ports_repository import OrderRepositoryPort, NotificationPort
from adapters_seedpeers import SeedPeerAdapters0, SeedPeerAdapters1, SeedPeerAdapters2, SeedPeerAdapters3, SeedPeerAdapters4
from core_seedpeers import SeedPeerCore0, SeedPeerCore1, SeedPeerCore2
from ports_seedpeers import SeedPeerPorts0, SeedPeerPorts1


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
    def _seed_couplings(self, p0: SeedPeerAdapters0, p1: SeedPeerAdapters1, p2: SeedPeerAdapters2, p3: SeedPeerAdapters3, p4: SeedPeerAdapters4, p5: SeedPeerCore0, p6: SeedPeerCore1, p7: SeedPeerCore2, p8: SeedPeerPorts0, p9: SeedPeerPorts1):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)
