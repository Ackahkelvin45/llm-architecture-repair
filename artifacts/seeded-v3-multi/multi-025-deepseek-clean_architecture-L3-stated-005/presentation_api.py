"""
Presentation layer: HTTP-style request handling.

Depends on the application layer only. Never imports infrastructure.

properties: external
"""

from application_service import OrderService
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1, SeedPeerInfrastructure2, SeedPeerInfrastructure3
from presentation_seedpeers import SeedPeerPresentation0


class OrderController:
    """Adapts raw request data into application service calls.

    properties: external
    """

    def __init__(self, service: OrderService) -> None:
        self._service = service

    def handle_create(self, body: dict) -> dict:
        order = self._service.create_order(body["order_id"], body["customer_id"])
        return {"order_id": order.order_id, "status": order.status}

    def handle_add_line(self, order_id: str, body: dict) -> dict:
        order = self._service.add_line(
            order_id,
            body["product_id"],
            int(body["quantity"]),
            int(body["unit_price_cents"]),
        )
        return {"order_id": order.order_id, "total_cents": order.total_cents()}

    def handle_place(self, order_id: str) -> dict:
        order = self._service.place_order(order_id)
        return {"order_id": order.order_id, "status": order.status}

    def handle_list(self) -> dict:
        orders = self._service.list_orders()
        return {"orders": [{"order_id": o.order_id, "total_cents": o.total_cents()} for o in orders]}
    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerDomain0, p3: SeedPeerDomain1, p4: SeedPeerInfrastructure0, p5: SeedPeerInfrastructure1, p6: SeedPeerInfrastructure2, p7: SeedPeerInfrastructure3, p8: SeedPeerPresentation0):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
