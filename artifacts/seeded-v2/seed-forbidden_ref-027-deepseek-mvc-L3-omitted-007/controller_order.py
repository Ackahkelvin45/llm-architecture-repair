"""Controller translating request payloads into service calls."""

from typing import List
from model_service import OrderService
from model_order import Order


class OrderController:
    """Handles order-related requests and returns view-ready responses."""

    def __init__(self, service: OrderService) -> None:
        self._service = service

    def place_order(self, request: dict) -> dict:
        """Handle order placement, returning a serialisable result."""
        try:
            customer = request.get("customer")
            if not customer:
                raise ValueError("customer is required")
            order = self._service.place_order(customer, request.get("lines", []))
            return {"ok": True, "data": self._serialize(order)}
        except (KeyError, ValueError) as exc:
            return {"ok": False, "error": str(exc)}

    def get_order(self, order_id: str) -> dict:
        """Handle a request for a single order."""
        try:
            order = self._service.get_order(order_id)
            return {"ok": True, "data": self._serialize(order)}
        except KeyError:
            return {"ok": False, "error": f"order {order_id} not found"}

    def quote_order(self, order_id: str) -> dict:
        """Handle a pricing quote request for an order."""
        try:
            return {"ok": True, "data": self._service.quote(order_id)}
        except KeyError:
            return {"ok": False, "error": f"order {order_id} not found"}

    @staticmethod
    def _serialize(order: Order) -> dict:
        """Convert an order aggregate into a plain dictionary."""
        return {
            "order_id": order.order_id,
            "customer": order.customer,
            "status": order.status,
            "lines": [
                {
                    "sku": line.sku,
                    "quantity": line.quantity,
                    "unit_price": line.unit_price,
                    "subtotal": line.subtotal,
                }
                for line in order.lines
            ],
            "item_count": order.item_count,
            "total": round(order.total, 2),
        }

