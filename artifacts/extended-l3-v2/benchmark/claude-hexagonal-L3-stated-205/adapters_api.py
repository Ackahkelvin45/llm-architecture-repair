"""Driving adapter exposing order placement over a simple API surface.

This adapter depends only on the OrderPlacementPort interface from the
ports layer; the concrete implementation is injected by the composition
root.
"""

from typing import Any, Dict

from ports_input import OrderPlacementPort


class OrderApiController:
    """A minimal HTTP-like controller for placing orders.

    Translates raw request dictionaries into calls against the
    OrderPlacementPort and returns plain dict responses.
    """

    def __init__(self, order_placement_port: OrderPlacementPort):
        self._order_placement_port = order_placement_port

    def handle_place_order_request(self, request_body: Dict[str, Any]) -> Dict[str, Any]:
        customer_id = request_body.get("customer_id")
        items = request_body.get("items", [])
        try:
            result = self._order_placement_port.place_order(customer_id, items)
            return {"status_code": 201, "body": result}
        except Exception as exc:  # noqa: BLE001 - simple demo error handling
            return {"status_code": 400, "body": {"error": str(exc)}}