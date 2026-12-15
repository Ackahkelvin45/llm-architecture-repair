"""HTTP-like controller translating requests into service calls."""

from __future__ import annotations

from typing import Any, Dict, Tuple

from model_order import Order
from model_service import (
    OrderService,
    OrderValidationError,
    PlaceOrderRequest,
)


class OrderController:
    """Translates transport-agnostic requests into service operations."""

    def __init__(self, service: OrderService) -> None:
        self._service = service

    def place_order(self, payload: Dict[str, Any]) -> Tuple[int, Dict[str, Any]]:
        """Handle a place-order request and return (status_code, body)."""
        try:
            request = PlaceOrderRequest(
                customer_id=str(payload.get("customer_id", "")),
                items=list(payload.get("items", [])),
            )
        except (TypeError, ValueError) as exc:
            return 400, {"error": f"malformed payload: {exc}"}

        try:
            result = self._service.place_order(request)
        except OrderValidationError as exc:
            return 422, {"error": str(exc)}

        return 201, {
            "order_id": result.order_id,
            "total": str(result.total.amount),
            "currency": result.total.currency,
            "status": result.status,
        }

    def get_order(self, order_id: int) -> Tuple[int, Dict[str, Any]]:
        """Handle an order lookup and return (status_code, body)."""
        order: Order | None = self._service.get_order(order_id)
        if order is None:
            return 404, {"error": "order not found"}
        return 200, {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "status": order.status,
            "line_count": len(order.lines),
            "total": str(order.total.amount),
            "currency": order.total.currency,
        }