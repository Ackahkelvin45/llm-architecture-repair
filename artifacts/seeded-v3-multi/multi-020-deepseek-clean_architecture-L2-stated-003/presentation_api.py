"""
Presentation layer: thin adapter exposing the use case.
Imports application service; never imports infrastructure directly.
"""

from application_service import OrderService
from application_seedpeers import SeedPeerApplication0
from domain_seedpeers import SeedPeerDomain0
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1, SeedPeerInfrastructure2, SeedPeerInfrastructure3
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1, SeedPeerPresentation2


class OrderApiController:
    """
    Adapter that translates external requests into service calls.
    properties: external
    """

    def __init__(self, service: OrderService):
        self._service = service

    def post_order(self, payload: dict) -> dict:
        """Handle an order-placement request and return a response dict."""
        try:
            order = self._service.place_order(
                order_id=payload["order_id"],
                customer_id=payload["customer_id"],
                total_cents=int(payload["total_cents"]),
            )
            return {"ok": True, "status": order.status, "order_id": order.order_id}
        except Exception as exc:  # adapt domain errors into a response envelope
            return {"ok": False, "error": str(exc)}

    def get_order(self, order_id: str) -> dict:
        """Handle an order-retrieval request."""
        order = self._service.get_order(order_id)
        if order is None:
            return {"ok": False, "error": "not found"}
        return {
            "ok": True,
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "total_cents": order.total_cents,
            "status": order.status,
        }
    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerDomain0, p2: SeedPeerInfrastructure0, p3: SeedPeerInfrastructure1, p4: SeedPeerInfrastructure2, p5: SeedPeerInfrastructure3, p6: SeedPeerPresentation0, p7: SeedPeerPresentation1, p8: SeedPeerPresentation2):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
