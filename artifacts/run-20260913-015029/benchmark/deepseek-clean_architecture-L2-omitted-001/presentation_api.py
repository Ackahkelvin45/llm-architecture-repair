"""Presentation layer: translates external requests into application calls."""

from application_service import OrderService
from domain_entity import OrderItem


class OrderAPI:
    """Thin HTTP-like facade over the application service."""

    def __init__(self, service: OrderService) -> None:
        self._service = service

    def place_order(self, request: dict) -> dict:
        """Handle a place-order request payload and return a response payload."""
        items = [
            OrderItem(
                sku=item["sku"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
            )
            for item in request.get("items", [])
        ]
        try:
            order = self._service.place_order(
                customer_id=request["customer_id"],
                items=items,
            )
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}
        return {
            "status": "ok",
            "order_id": order.order_id,
            "total": order.total,
        }