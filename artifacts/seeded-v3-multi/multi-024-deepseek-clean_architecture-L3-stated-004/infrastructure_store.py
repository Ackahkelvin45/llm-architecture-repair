"""Infrastructure layer: concrete adapters for the domain ports.

This module may import domain (to satisfy the port contracts) but the
application layer never imports it back.
"""
import itertools
from typing import Dict, Optional

from domain_entity import Order
from domain_ports import OrderRepository, PricingGateway, IdGenerator
from application_seedpeers import SeedPeerApplication0
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1, SeedPeerInfrastructure2
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1, SeedPeerPresentation2


class InMemoryOrderRepository(OrderRepository):
    """Dictionary-backed order store implementing the persistence port.

    properties: transactional
    """

    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        return self._orders.get(order_id)

    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerDomain0, p2: SeedPeerDomain1, p3: SeedPeerInfrastructure0, p4: SeedPeerInfrastructure1, p5: SeedPeerInfrastructure2, p6: SeedPeerPresentation0, p7: SeedPeerPresentation1, p8: SeedPeerPresentation2):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)


class StaticPricingGateway(PricingGateway):
    """Fixed price table standing in for a remote pricing service.

    properties: external
    """

    PRICES = {"WIDGET": 9.99, "GADGET": 24.50, "GIZMO": 4.25}

    def unit_price(self, sku: str) -> float:
        if sku not in self.PRICES:
            raise KeyError(sku)
        return self.PRICES[sku]


class SequentialIdGenerator(IdGenerator):
    """Deterministic identifier generator for orders."""

    def __init__(self, prefix: str = "ORD") -> None:
        self._prefix = prefix
        self._counter = itertools.count(1)

    def next_id(self) -> str:
        return f"{self._prefix}-{next(self._counter):05d}"