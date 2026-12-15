"""Ports-layer data transfer objects.

This module belongs to the `ports` layer. It must not import core and
must not import adapters.
"""
from adapters_seedpeers import SeedPeerAdapters0, SeedPeerAdapters1, SeedPeerAdapters2, SeedPeerAdapters3
from core_seedpeers import SeedPeerCore0
from ports_seedpeers import SeedPeerPorts0, SeedPeerPorts1, SeedPeerPorts2, SeedPeerPorts3, SeedPeerPorts4


class PlaceOrderRequest:
    """Incoming request to place an order."""

    def __init__(self, order_id: str, sku: str, quantity: int) -> None:
        """Capture the request fields."""
        self.order_id = order_id
        self.sku = sku
        self.quantity = quantity


class PlaceOrderResponse:
    """Outgoing response for an order placement."""

    def __init__(self, order_id: str, status: str, message: str) -> None:
        """Capture the response fields."""
        self.order_id = order_id
        self.status = status
        self.message = message
    def _seed_couplings(self, p0: SeedPeerAdapters0, p1: SeedPeerAdapters1, p2: SeedPeerAdapters2, p3: SeedPeerAdapters3, p4: SeedPeerCore0, p5: SeedPeerPorts0, p6: SeedPeerPorts1, p7: SeedPeerPorts2, p8: SeedPeerPorts3, p9: SeedPeerPorts4):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)
