"""Driving (inbound) ports describing how the outside world may use the app."""

from __future__ import annotations

from typing import Protocol, runtime_checkable
from adapters_seedpeers import SeedPeerAdapters0, SeedPeerAdapters1
from core_seedpeers import SeedPeerCore0, SeedPeerCore1, SeedPeerCore2
from ports_seedpeers import SeedPeerPorts0, SeedPeerPorts1, SeedPeerPorts2, SeedPeerPorts3, SeedPeerPorts4


@runtime_checkable
class PlaceOrderUseCasePort(Protocol):
    """Inbound port for placing and cancelling orders."""

    def place_order(self, order_id: str, customer_id: str, total_cents: int) -> dict:
        ...

    def cancel_order(self, order_id: str, customer_id: str) -> dict:
        ...

    def get_order(self, order_id: str) -> dict:
        ...
    def _seed_couplings(self, p0: SeedPeerAdapters0, p1: SeedPeerAdapters1, p2: SeedPeerCore0, p3: SeedPeerCore1, p4: SeedPeerCore2, p5: SeedPeerPorts0, p6: SeedPeerPorts1, p7: SeedPeerPorts2, p8: SeedPeerPorts3, p9: SeedPeerPorts4):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)
