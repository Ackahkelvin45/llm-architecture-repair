"""HTTP-agnostic controller for order operations.

The controller translates raw request payloads into service calls and
turns service results into response-shaped dictionaries. It contains no
business rules of its own.
"""

from typing import Any, Dict

from model_order import OrderLine
from model_repository import OrderRepository
from view_order import OrderView
from model_service import OrderService


class OrderController:
    """Coordinates incoming requests, the service layer and the view.

    Exposes intent-focused methods (place, fetch) that accept primitive
    payloads and return status codes plus serialized bodies.
    """

    def __init__(self, service: OrderService, view: OrderView) -> None:
        self._service = service
        self._view = view

    def place_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Validate a request payload and place an order via the service."""
        customer = payload.get("customer")
        raw_lines = payload.get("lines", [])
        if not customer:
            return {"status": 400, "body": {"error": "customer is required"}}
        if not raw_lines:
            return {"status": 400, "body": {"error": "at least one line is required"}}

        lines = []
        for raw in raw_lines:
            try:
                lines.append(
                    OrderLine(
                        product_id=raw["product_id"],
                        quantity=int(raw["quantity"]),
                        unit_price=float(raw["unit_price"]),
                    )
                )
            except (KeyError, TypeError, ValueError):
                return {
                    "status": 400,
                    "body": {"error": f"invalid line: {raw!r}"},
                }

        order = self._service.place_order(customer=customer, lines=lines)
        return {"status": 201, "body": self._view.render_order(order)}

    def get_order(self, order_id: str) -> Dict[str, Any]:
        """Fetch an order by id and serialize it for the client."""
        order = self._service.get_order(order_id)
        if order is None:
            return {"status": 404, "body": {"error": "order not found"}}
        return {"status": 200, "body": self._view.render_order(order)}