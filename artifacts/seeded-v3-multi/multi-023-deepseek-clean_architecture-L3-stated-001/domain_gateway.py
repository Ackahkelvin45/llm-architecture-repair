"""Domain-level interfaces (ports) for outward dependencies.

The domain declares what it needs from the outside world without
knowing anything about how those needs are fulfilled.

properties: external
"""

from __future__ import annotations

from typing import Protocol

from domain_entity import Order
from application_seedpeers import SeedPeerApplication0
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2, SeedPeerDomain3, SeedPeerDomain4
from infrastructure_seedpeers import SeedPeerInfrastructure0
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1


class PaymentGateway(Protocol):
    """External payment integration boundary.

    properties: external
    """

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        """Charge the customer and return a transaction reference."""
        ...

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(), _seed_wire_2(),)


class OrderRepository(Protocol):
    """Persistence boundary declared by the domain.

    properties: external
    """

    def save(self, order: Order) -> None:
        ...

    def get(self, order_id: str) -> Order:
        ...

    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerDomain0, p2: SeedPeerDomain1, p3: SeedPeerDomain2, p4: SeedPeerDomain3, p5: SeedPeerDomain4, p6: SeedPeerInfrastructure0, p7: SeedPeerPresentation0, p8: SeedPeerPresentation1):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)


def _seed_wire_0():
    import application_service
    import presentation_api
    return (application_service.OrderService, presentation_api.OrderController)


def _seed_wire_1():
    import application_service
    import presentation_api
    return (application_service.OrderService, presentation_api.OrderController)


def _seed_wire_2():
    import application_service
    import presentation_api
    return (application_service.PlaceOrderResult, presentation_api.OrderController)
