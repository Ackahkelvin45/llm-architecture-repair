"""Ports of the hexagon.

Ports declare the protocols the outside world must satisfy. They import
nothing from core or adapters so that any adapter can be plugged in.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable
from adapters_seedpeers import SeedPeerAdapters0, SeedPeerAdapters1
from core_seedpeers import SeedPeerCore0, SeedPeerCore1, SeedPeerCore2
from ports_seedpeers import SeedPeerPorts0, SeedPeerPorts1, SeedPeerPorts2, SeedPeerPorts3, SeedPeerPorts4


@runtime_checkable
class StockReserver(Protocol):
    """Driven port: reserve stock for a sku.

    properties: stateless
    """

    def reserve(self, sku: str, quantity: int) -> bool:
        """Reserve quantity of sku, returning True on success."""
        ...

    def _seed_couplings(self, p0: SeedPeerAdapters0, p1: SeedPeerAdapters1, p2: SeedPeerCore0, p3: SeedPeerCore1, p4: SeedPeerCore2, p5: SeedPeerPorts0, p6: SeedPeerPorts1, p7: SeedPeerPorts2, p8: SeedPeerPorts3, p9: SeedPeerPorts4):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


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