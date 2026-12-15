"""Controller layer for order placement.

Translates incoming requests into service calls and shapes the results that
the view layer will render. It holds no domain rules of its own.
"""

from model_order import Order
from model_service import OrderService


class OrderController:
    """Handles order requests by delegating to the OrderService."""

    def __init__(self, service: OrderService) -> None:
        self._service = service

    def create_order(self, request: dict) -> dict:
        """Validate request shape, place the order and return a result dict."""
        try:
            items = [
                (item["sku"], int(item["unit_price_cents"]), int(item["quantity"]))
                for item in request.get("items", [])
            ]
            order = self._service.place_order(
                order_id=str(request["order_id"]),
                customer_id=str(request["customer_id"]),
                items=items,
            )
        except (KeyError, TypeError) as exc:
            return {"status": 400, "error": f"malformed request: {exc}"}
        except ValueError as exc:
            return {"status": 422, "error": str(exc)}

        return {"status": 201, "order": self._serialise(order)}

    def show_order(self, order_id: str) -> dict:
        """Return the serialised order or an error result."""
        try:
            order = self._service.get_order(order_id)
        except ValueError as exc:
            return {"status": 404, "error": str(exc)}
        return {"status": 200, "order": self._serialise(order)}

    @staticmethod
    def _serialise(order: Order) -> dict:
        """Convert an Order aggregate into a plain dict for the view."""
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "lines": [
                {
                    "sku": line.sku,
                    "unit_price_cents": line.unit_price_cents,
                    "quantity": line.quantity,
                    "subtotal_cents": line.subtotal_cents(),
                }
                for line in order.lines
            ],
            "total_cents": order.total_cents(),
        }