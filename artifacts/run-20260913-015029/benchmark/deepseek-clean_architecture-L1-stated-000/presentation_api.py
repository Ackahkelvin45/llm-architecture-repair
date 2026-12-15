"""Presentation layer: HTTP-like API endpoints for order placement.

This module translates external requests into application-layer calls.
It is forbidden from importing any infrastructure module directly; it
talks only to the application service.
"""

from application_service import OrderService


class OrderApiController:
    """A thin adapter exposing order operations as simple API calls.

    The controller knows nothing about persistence or domain rules; it
    merely validates the raw request shape and delegates to the service.
    """

    def __init__(self, order_service: "OrderService") -> None:
        """Store the injected application service."""
        self._order_service = order_service

    def place_order(self, payload: dict) -> dict:
        """Handle a 'place order' request and return a response dict."""
        customer_id = payload.get("customer_id")
        items = payload.get("items")

        if not customer_id:
            return {"status": 400, "error": "customer_id is required"}
        if not items:
            return {"status": 400, "error": "items are required"}

        try:
            order_id = self._order_service.place_order(
                customer_id=customer_id,
                items=[(item["sku"], item["quantity"], item["unit_price"]) for item in items],
            )
        except ValueError as exc:
            return {"status": 422, "error": str(exc)}

        return {"status": 201, "order_id": order_id}


class OrderReportController:
    """A second presentation adapter for read-only order reporting."""

    def __init__(self, order_service: "OrderService") -> None:
        """Store the injected application service."""
        self._order_service = order_service

    def get_order(self, order_id: str) -> dict:
        """Return a serialisable view of an existing order."""
        order = self._order_service.get_order(order_id)
        if order is None:
            return {"status": 404, "error": "order not found"}

        return {
            "status": 200,
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "total": order.total,
        }