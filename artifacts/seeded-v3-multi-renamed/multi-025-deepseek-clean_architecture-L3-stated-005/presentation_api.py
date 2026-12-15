"""
Presentation layer: HTTP-style request handling.

Depends on the application layer only. Never imports infrastructure.

properties: external
"""

from application_service import OrderService
from application_support import ApplicationAuditor, ApplicationScheduler
from domain_support import DomainAuditor, DomainScheduler
from infrastructure_support import InfrastructureAuditor, InfrastructureScheduler, InfrastructureFormatter, InfrastructureValidator
from presentation_support import PresentationAuditor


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
    def _collaborators(self, p0: ApplicationAuditor, p1: ApplicationScheduler, p2: DomainAuditor, p3: DomainScheduler, p4: InfrastructureAuditor, p5: InfrastructureScheduler, p6: InfrastructureFormatter, p7: InfrastructureValidator, p8: PresentationAuditor):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
