"""Presentation layer: HTTP-ish API handlers for the order placement feature."""
from typing import Any, Dict

from application_service import OrderPlacementService
from domain_entity import DomainError


class OrderApiController:
    """Thin controller that translates requests into application service calls."""

    def __init__(self, service: OrderPlacementService) -> None:
        self._service = service

    def place_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a POST /orders style request and return a serialisable result."""
        try:
            receipt = self._service.place_order(
                customer_id=payload["customer_id"],
                sku=payload["sku"],
                quantity=payload["quantity"],
                unit_price=payload["unit_price"],
            )
        except DomainError as exc:
            return {"status": "error", "message": str(exc)}
        return {"status": "ok", "order_id": receipt.order_id, "total": receipt.total}

    def get_order(self, order_id: str) -> Dict[str, Any]:
        """Handle a GET /orders/{id} style request."""
        try:
            order = self._service.get_order(order_id)
        except DomainError as exc:
            return {"status": "error", "message": str(exc)}
        return {
            "status": "ok",
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "lines": [
                {"sku": line.sku, "quantity": line.quantity, "unit_price": line.unit_price}
                for line in order.lines
            ],
            "total": order.total(),
        }