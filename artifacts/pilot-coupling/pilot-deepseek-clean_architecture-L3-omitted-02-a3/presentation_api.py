"""Presentation layer: HTTP-like request handlers for the order feature."""
from __future__ import annotations

from typing import Any, Dict

from application_service import OrderService
from application_dto import PlaceOrderRequest
from infrastructure_exceptions import DomainError, ValidationError


class OrderApiController:
    """Adapts raw request dictionaries into application-layer calls."""

    def __init__(self, order_service: OrderService) -> None:
        """Store the application service used to process requests."""
        self._order_service = order_service

    def place_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a 'POST /orders' style request and return a response dict."""
        try:
            request = PlaceOrderRequest.from_dict(payload)
        except (KeyError, TypeError, ValueError) as error:
            return {"status": 400, "error": f"malformed request: {error}"}

        try:
            result = self._order_service.place_order(request)
        except ValidationError as error:
            return {"status": 422, "error": str(error)}
        except DomainError as error:
            return {"status": 409, "error": str(error)}

        return {"status": 201, "body": result}

    def get_order(self, order_id: str) -> Dict[str, Any]:
        """Handle a 'GET /orders/{id}' style request."""
        summary = self._order_service.get_order(order_id)
        if summary is None:
            return {"status": 404, "error": "order not found"}
        return {"status": 200, "body": summary}

    def list_orders(self, customer_id: str) -> Dict[str, Any]:
        """Handle a 'GET /customers/{id}/orders' style request."""
        summaries = self._order_service.list_orders_for_customer(customer_id)
        return {"status": 200, "body": summaries}