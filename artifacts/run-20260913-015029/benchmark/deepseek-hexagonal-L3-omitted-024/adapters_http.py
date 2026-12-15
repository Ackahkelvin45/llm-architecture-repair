"""Driving adapter: a tiny CLI/HTTP-like entry point for order placement."""

from __future__ import annotations

from ports_interfaces import OrderServicePort


class OrderController:
    """Driving adapter translating request data into service calls."""

    def __init__(self, service: OrderServicePort) -> None:
        """Wire the controller with the order service port."""
        self._service = service

    def handle_place_order(self, payload: dict) -> dict:
        """Handle a place-order request and return a response payload."""
        try:
            total = self._service.place_order(
                order_id=payload["order_id"],
                customer_id=payload["customer_id"],
                items=[tuple(item) for item in payload["items"]],
            )
            return {"status": "ok", "order_id": payload["order_id"], "total": total}
        except (ValueError, KeyError) as exc:
            return {"status": "error", "message": str(exc)}