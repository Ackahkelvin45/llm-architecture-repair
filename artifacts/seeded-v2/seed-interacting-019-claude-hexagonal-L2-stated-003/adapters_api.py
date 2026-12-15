"""Driving presentation adapter module.

Exposes the order-placement use case through a simple in-process API
facade (simulating an HTTP controller). It depends on the ports layer
interface for the use case, and is composed together with the core
service and the stateful repository adapter at the application's
composition root (see the __main__ block below).
"""

from typing import Any, Dict

from ports_order import OrderServicePort
from core_domain import OrderNotFoundError, OrderValidationError


class OrderApiAdapter:
    """Simulated REST-style adapter exposing order operations.

    Depends only on the OrderServicePort abstraction, never on a
    concrete service implementation, keeping the driving side decoupled
    from the core.

    properties: none
    """

    def __init__(self, service: OrderServicePort):
        self._service = service

    def handle_place_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            product_name = payload["product_name"]
            quantity = payload["quantity"]
            order = self._service.place_order(product_name, quantity)
            return {"status": 201, "body": order}
        except OrderValidationError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except KeyError as exc:
            return {"status": 400, "body": {"error": f"missing field: {exc}"}}

    def handle_get_order(self, order_id: int) -> Dict[str, Any]:
        try:
            order = self._service.get_order(order_id)
            return {"status": 200, "body": order}
        except OrderNotFoundError as exc:
            return {"status": 404, "body": {"error": str(exc)}}

    def handle_list_orders(self) -> Dict[str, Any]:
        return {"status": 200, "body": self._service.list_orders()}


if __name__ == "__main__":
    # Composition root: wires the stateful adapter, the core service,
    # and the driving adapter together.
    from adapters_repository import InMemoryOrderRepository
    from core_service import OrderService

    repository = InMemoryOrderRepository()
    service = OrderService(repository)
    api = OrderApiAdapter(service)

    create_response = api.handle_place_order({"product_name": "Widget", "quantity": 3})
    print("Create:", create_response)

    order_id = create_response["body"]["order_id"]
    get_response = api.handle_get_order(order_id)
    print("Get:", get_response)

    list_response = api.handle_list_orders()
    print("List:", list_response)