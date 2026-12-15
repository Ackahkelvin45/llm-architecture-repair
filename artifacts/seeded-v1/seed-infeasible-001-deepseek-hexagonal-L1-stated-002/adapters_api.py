"""Driving adapter: an HTTP-like API facade over the OrderServicePort.

This adapter turns primitive request payloads into port calls and formats
responses. It depends only on the driving port abstraction.
"""

from typing import Any, Dict, List

from ports_interfaces import OrderServicePort


class OrderApiAdapter:
    """A thin inbound adapter exposing order placement as handler methods."""

    def __init__(self, service: OrderServicePort) -> None:
        """Inject the driving port implementation (the core service)."""
        self._service = service

    def handle_place_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a place-order request and return an API-shaped response."""
        try:
            snapshot = self._service.place_order(
                customer_id=str(payload.get("customer_id", "")),
                lines=list(payload.get("lines", [])),
            )
        except (KeyError, ValueError, TypeError) as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        return {"status": 201, "body": snapshot}

    def handle_list_lines(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Validate the shape of order lines before forwarding them."""
        lines: List[Dict[str, Any]] = payload.get("lines", [])
        if not isinstance(lines, list):
            return {"status": 400, "body": {"error": "lines must be a list"}}
        return {"status": 200, "body": {"lines": lines}}