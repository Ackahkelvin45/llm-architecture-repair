"""Composition root wiring infrastructure, application and presentation together.

This module intentionally holds only factory functions, as permitted for a
wiring module, and is the sole place allowed to know about every layer at once.
"""

from infrastructure_repository import InMemoryOrderRepository
from infrastructure_unit_of_work import InMemoryUnitOfWork
from infrastructure_payment_gateway import SimplePaymentGateway
from application_service import OrderService
from presentation_api import OrderController


def build_order_controller() -> OrderController:
    """Assemble the full order placement dependency graph and return the controller."""
    repository = InMemoryOrderRepository()
    unit_of_work = InMemoryUnitOfWork(repository)
    payment_gateway = SimplePaymentGateway()
    order_service = OrderService(unit_of_work, payment_gateway)
    return OrderController(order_service)


if __name__ == "__main__":
    controller = build_order_controller()
    result = controller.place_order(
        {
            "order_id": "ORD-1",
            "customer_id": "CUST-1",
            "items": [{"sku": "SKU-1", "quantity": 2, "unit_price_cents": 500}],
        }
    )
    print(result)
    print(controller.get_order("ORD-1"))