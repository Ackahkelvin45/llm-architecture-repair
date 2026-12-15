"""Minimal HTTP-ish presentation adapter built on the application handler."""

from __future__ import annotations

from typing import Any, Dict

from application_handler import PlaceOrderHandler


class HttpPlaceOrderController:
    """Adapter translating a request payload into handler calls and responses."""

    def __init__(self, handler: PlaceOrderHandler) -> None:
        self._handler = handler

    def post_order(self, body: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a POST /orders request, returning status and JSON body."""
        result = self._handler.handle(body)
        if result.get("ok"):
            return {
                "status": 201,
                "body": {
                    "order_id": result["order_id"],
                    "total": result["total"],
                    "currency": result["currency"],
                },
            }
        return {"status": 400, "body": {"error": result.get("error", "bad request")}}