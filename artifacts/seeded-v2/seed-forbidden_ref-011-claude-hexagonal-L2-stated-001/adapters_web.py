"""Presentation adapter exposing the order placement use case over a simple API."""
from typing import Dict, Any

from ports_order_api import PlaceOrderPort
from core_service import OrderService
from adapters_persistence import InMemoryOrderRepository


class OrderController:
    """Driving adapter that dispatches incoming requests to the input port.

    properties: presentation
    """

    def __init__(self, use_case: PlaceOrderPort):
        self._use_case = use_case

    def handle_place_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        order_id = self._use_case.place_order(payload["customer_id"], payload["items"])
        return {"status": "created", "order_id": order_id}

    def handle_get_order(self, order_id: int) -> Dict[str, Any]:
        return self._use_case.get_order_summary(order_id)


def build_application() -> OrderController:
    """Wire up adapters and core service into a runnable application."""
    repository = InMemoryOrderRepository()
    service = OrderService(repository)
    return OrderController(service)


if __name__ == "__main__":
    controller = build_application()
    result = controller.handle_place_order({
        "customer_id": "cust-1",
        "items": [{"product_id": "sku-1", "quantity": 2, "unit_price": 9.5}],
    })
    print(result)
    print(controller.handle_get_order(result["order_id"]))