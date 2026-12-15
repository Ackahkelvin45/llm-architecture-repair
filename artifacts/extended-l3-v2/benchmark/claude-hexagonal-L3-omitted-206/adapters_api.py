"""Driving adapter exposing the order feature as a simple API controller."""

from core_exceptions import DomainError


class OrderApiController:
    """A minimal HTTP-like controller that drives the OrderService.

    This represents the 'driving side' adapter in Hexagonal Architecture:
    an external actor (here, a fake request dict) calls into the
    application core through this adapter.
    """

    def __init__(self, order_service):
        self._order_service = order_service

    def handle_place_order(self, request: dict) -> dict:
        """Handle a place-order request and return a response dict."""
        try:
            customer_id = request["customer_id"]
            items = request["items"]  # list of (product_id, quantity)
            order = self._order_service.place_order(customer_id, items)
            return {
                "status": 201,
                "order_id": order.order_id,
                "total": order.calculate_total(),
                "order_status": order.status,
            }
        except DomainError as exc:
            return {"status": 400, "error": str(exc)}

    def handle_get_order(self, order_id: str) -> dict:
        """Handle a get-order request and return a response dict."""
        try:
            order = self._order_service.get_order(order_id)
            return {
                "status": 200,
                "order_id": order.order_id,
                "total": order.calculate_total(),
                "order_status": order.status,
            }
        except DomainError as exc:
            return {"status": 404, "error": str(exc)}

    def handle_cancel_order(self, order_id: str) -> dict:
        """Handle a cancel-order request and return a response dict."""
        try:
            order = self._order_service.cancel_order(order_id)
            return {
                "status": 200,
                "order_id": order.order_id,
                "order_status": order.status,
            }
        except DomainError as exc:
            return {"status": 400, "error": str(exc)}