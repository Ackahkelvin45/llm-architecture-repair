"""
Infrastructure composition root: wires concrete adapters into the service.
This is the only place presentation, application, and infrastructure meet.
"""

from application_service import OrderService
from infrastructure_gateway import StubPaymentGateway
from infrastructure_store import InMemoryOrderRepository
from presentation_api import OrderApiController


def build_controller() -> OrderApiController:
    """Construct a fully wired controller for the API."""
    repository = InMemoryOrderRepository()
    gateway = StubPaymentGateway()
    service = OrderService(repository, gateway)
    return OrderApiController(service)


if __name__ == "__main__":
    controller = build_controller()
    response = controller.post_order(
        {"order_id": "ORD-1", "customer_id": "CUST-1", "total_cents": 2500}
    )
    print(response)
    print(controller.get_order("ORD-1"))