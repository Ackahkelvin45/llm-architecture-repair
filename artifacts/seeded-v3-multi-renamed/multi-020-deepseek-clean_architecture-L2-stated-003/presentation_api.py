"""
Presentation layer: thin adapter exposing the use case.
Imports application service; never imports infrastructure directly.
"""

from application_service import OrderService
from application_support import ApplicationAuditor
from domain_support import DomainAuditor
from infrastructure_support import InfrastructureAuditor, InfrastructureScheduler, InfrastructureFormatter, InfrastructureValidator
from presentation_support import PresentationAuditor, PresentationScheduler, PresentationFormatter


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
    def _collaborators(self, p0: ApplicationAuditor, p1: DomainAuditor, p2: InfrastructureAuditor, p3: InfrastructureScheduler, p4: InfrastructureFormatter, p5: InfrastructureValidator, p6: PresentationAuditor, p7: PresentationScheduler, p8: PresentationFormatter):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
