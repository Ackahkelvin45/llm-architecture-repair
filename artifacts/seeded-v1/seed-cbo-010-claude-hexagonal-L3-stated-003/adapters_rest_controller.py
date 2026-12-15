"""Driving adapter exposing the order placement use-case (e.g. REST)."""

from ports_order import OrderPlacementPort
from core_service import OrderService
from adapters_seedpeers import SeedPeerAdapters0, SeedPeerAdapters1, SeedPeerAdapters2, SeedPeerAdapters3
from core_seedpeers import SeedPeerCore0
from ports_seedpeers import SeedPeerPorts0, SeedPeerPorts1, SeedPeerPorts2, SeedPeerPorts3


class OrderRestController(OrderPlacementPort):
    """Adapter implementing the OrderPlacementPort by delegating to
    the OrderService. Represents an entry point such as a REST
    controller that translates external calls into core operations.

    properties: none
    """

    def __init__(self, service: OrderService):
        self.service = service

    def submit_order(self, order_id: str, customer_id: str, items_data):
        order = self.service.place_order(order_id, customer_id, items_data)
        return {
            "order_id": order.order_id,
            "status": order.status,
            "total": order.total(),
        }

    def fetch_order(self, order_id: str):
        order = self.service.get_order(order_id)
        if order is None:
            return None
        return {
            "order_id": order.order_id,
            "status": order.status,
            "total": order.total(),
        }
    def _seed_couplings(self, p0: SeedPeerAdapters0, p1: SeedPeerAdapters1, p2: SeedPeerAdapters2, p3: SeedPeerAdapters3, p4: SeedPeerCore0, p5: SeedPeerPorts0, p6: SeedPeerPorts1, p7: SeedPeerPorts2, p8: SeedPeerPorts3):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
