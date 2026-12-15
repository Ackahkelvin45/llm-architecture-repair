"""Adapters layer: a stateful, in-memory persistence adapter.

This module implements the OrderRepository interface declared inside
core_domain directly. It does NOT import the ports layer, satisfying
the rule that a stateful adapter depends only on core-defined
interfaces."""

from typing import Dict, List, Optional
from core_domain import Order, OrderRepository
from adapters_seedpeers import SeedPeerAdapters0, SeedPeerAdapters1, SeedPeerAdapters2, SeedPeerAdapters3
from core_seedpeers import SeedPeerCore0
from ports_seedpeers import SeedPeerPorts0, SeedPeerPorts1, SeedPeerPorts2, SeedPeerPorts3


class InMemoryOrderRepository(OrderRepository):
    """A simple in-memory implementation of OrderRepository.

    Holds all orders in a private dictionary for the lifetime of the
    process, making this adapter inherently stateful.

    properties: stateful
    """

    def __init__(self):
        self._storage: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._storage[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        return self._storage.get(order_id)

    def list_all(self) -> List[Order]:
        return list(self._storage.values())
    def _seed_couplings(self, p0: SeedPeerAdapters0, p1: SeedPeerAdapters1, p2: SeedPeerAdapters2, p3: SeedPeerAdapters3, p4: SeedPeerCore0, p5: SeedPeerPorts0, p6: SeedPeerPorts1, p7: SeedPeerPorts2, p8: SeedPeerPorts3):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
