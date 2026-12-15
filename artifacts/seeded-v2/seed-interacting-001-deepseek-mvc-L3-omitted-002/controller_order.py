"""Controller layer for order placement.

The controller translates input coming from the outside world into calls
on the service, and shapes the result into a form the view can render.
It contains no business rules itself.
"""

from typing import Dict, List

from model_order import Order


class OrderController:
    """Coordinates order-related requests between views and the service."""

    def __init__(self, order_service) -> None:
        self._order_service = order_service

    def create_order(self, payload: Dict) -> Dict:
        """Handle a request to create a new order from a payload.

        Expected payload shape:
            {"customer_id": str, "items": [{"sku": str, "quantity": int,
             "unit_price_cents": int}, ...]}

        Returns a response dictionary describing the created order or an error.
        """
        customer_id = payload.get("customer_id")
        if not customer_id:
            return {"status": "error", "message": "customer_id is required"}

        items = payload.get("items") or []
        if not items:
            return {"status": "error", "message": "at least one item is required"}

        try:
            order = self._order_service.place_order(customer_id, items)
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "ok",
            "order": self._to_dict(order),
        }

    def get_order(self, order_id: str) -> Dict:
        """Handle a request to fetch a single order by id."""
        order = self._order_service.get_order(order_id)
        if order is None:
            return {"status": "error", "message": f"order {order_id} not found"}
        return {"status": "ok", "order": self._to_dict(order)}

    def list_orders(self) -> Dict:
        """Handle a request to list every order."""
        orders: List[Order] = self._order_service.list_orders()
        return {
            "status": "ok",
            "orders": [self._to_dict(order) for order in orders],
        }

    @staticmethod
    def _to_dict(order: Order) -> Dict:
        """Convert an Order aggregate into a plain dictionary."""
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "total_cents": order.total_cents(),
            "lines": [
                {
                    "sku": line.sku,
                    "quantity": line.quantity,
                    "unit_price_cents": line.unit_price_cents,
                    "line_total_cents": line.line_total_cents(),
                }
                for line in order.lines
            ],
        }