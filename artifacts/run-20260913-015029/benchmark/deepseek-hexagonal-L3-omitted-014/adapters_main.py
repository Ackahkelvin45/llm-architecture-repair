"""Composition root: wires adapters into the service and runs a demo."""

from adapters_external import ConsoleNotificationAdapter, PercentageDiscountGateway
from adapters_http import OrderController
from adapters_persistence import InMemoryOrderRepository
from core_service import OrderService


def build_controller() -> OrderController:
    """Construct the fully wired inbound adapter."""
    repository = InMemoryOrderRepository()
    discounts = PercentageDiscountGateway(percent=15.0, vip_customers={"cust-vip"})
    notifications = ConsoleNotificationAdapter()
    service = OrderService(repository, discounts, notifications)
    return OrderController(service)


if __name__ == "__main__":
    controller = build_controller()
    request = {
        "customer_id": "cust-vip",
        "items": [
            {"sku": "WIDGET-1", "quantity": 3, "unit_price": 9.99},
            {"sku": "GADGET-7", "quantity": 1, "unit_price": 49.50},
        ],
    }
    print(controller.handle_place_order(request))