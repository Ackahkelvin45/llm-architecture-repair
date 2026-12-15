"""Adapters module - presentation/driving adapter.

Simulates a lightweight API layer (no third-party frameworks). This
adapter is not stateful in the architectural sense (it holds no
persisted business data itself); it simply wires the ports interface to
a concrete core service, and translates plain request/response dicts.
"""

from ports_order_port import OrderPort
from core_service import OrderService
from adapters_memory_repository import InMemoryOrderRepository


class OrderApiAdapter:
    """Driving adapter exposing HTTP-like handlers for order operations.

    properties: stateless
    """

    def __init__(self, order_port: OrderPort):
        self._order_port = order_port

    def handle_place_order(self, request: dict) -> dict:
        """Handle a 'place order' request payload and return a response."""
        try:
            result = self._order_port.place_order(
                customer_name=request["customer_name"],
                item=request["item"],
                quantity=request["quantity"],
            )
            return {"status": 201, "body": result}
        except (KeyError, ValueError) as exc:
            return {"status": 400, "body": {"error": str(exc)}}

    def handle_get_order(self, order_id: int) -> dict:
        """Handle a 'get order' request and return a response."""
        try:
            result = self._order_port.get_order(order_id)
            return {"status": 200, "body": result}
        except KeyError as exc:
            return {"status": 404, "body": {"error": str(exc)}}

    def handle_list_orders(self) -> dict:
        """Handle a 'list orders' request and return a response."""
        return {"status": 200, "body": self._order_port.list_orders()}


def build_default_adapter() -> OrderApiAdapter:
    """Compose the hexagon: repository -> service -> api adapter."""
    repository = InMemoryOrderRepository()
    service = OrderService(repository)
    return OrderApiAdapter(service)


if __name__ == "__main__":
    api = build_default_adapter()
    created = api.handle_place_order(
        {"customer_name": "Alice", "item": "Widget", "quantity": 3}
    )
    print(created)
    order_id = created["body"]["order_id"]
    print(api.handle_get_order(order_id))
    print(api.handle_list_orders())