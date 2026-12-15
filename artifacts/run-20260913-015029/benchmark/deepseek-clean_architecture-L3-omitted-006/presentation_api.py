"""Presentation layer: HTTP-ish API surface for order placement.

This module contains no business rules. It translates a request dictionary
into a call on an Application Service and formats the result.
"""

from typing import Any, Dict

from application_service import OrderApplicationService
from domain_entity import DomainError


class OrderAPI:
    """Thin API controller that adapts requests to the application service."""

    def __init__(self, order_service: OrderApplicationService) -> None:
        """Store the injected application service used to fulfil requests."""
        self._order_service = order_service

    def place_order(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a 'place order' request and return an API-shaped response."""
        try:
            customer_id = request["customer_id"]
            sku = request["sku"]
            quantity = int(request["quantity"])
        except (KeyError, TypeError, ValueError) as exc:
            return {"status": 400, "error": f"invalid request: {exc}"}

        try:
            order = self._order_service.place_order(customer_id, sku, quantity)
        except DomainError as exc:
            return {"status": 422, "error": str(exc)}

        return {
            "status": 201,
            "body": {
                "order_id": order.order_id,
                "customer_id": order.customer_id,
                "sku": order.sku,
                "quantity": order.quantity,
                "status": order.status,
            },
        }

    def get_order(self, order_id: str) -> Dict[str, Any]:
        """Handle a 'get order' request and return an API-shaped response."""
        order = self._order_service.get_order(order_id)
        if order is None:
            return {"status": 404, "error": "order not found"}
        return {
            "status": 200,
            "body": {
                "order_id": order.order_id,
                "customer_id": order.customer_id,
                "sku": order.sku,
                "quantity": order.quantity,
                "status": order.status,
            },
        }