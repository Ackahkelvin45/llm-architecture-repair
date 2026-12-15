"""Driving adapter exposing the order placement use case through a
simplified, dictionary-based HTTP-like API. This is the primary/driving
side of the hexagon."""

from typing import Dict
from core_order_service import OrderService
from core_exceptions import DomainError


class OrderApiAdapter:
    """Driving adapter translating simple request/response dictionaries
    into calls against the core OrderService."""

    def __init__(self, order_service: OrderService):
        self._service = order_service

    def handle_place_order_request(self, request: Dict) -> Dict:
        """Handle an incoming 'place order' request payload and return a
        response payload describing the outcome."""
        try:
            order = self._service.place_order(
                request["customer_id"], request["items"]
            )
            return {
                "status": 201,
                "order_id": order.order_id,
                "total": order.total_amount,
                "order_status": order.status,
            }
        except DomainError as exc:
            return {"status": 400, "error": str(exc)}

    def handle_get_order_request(self, order_id: str) -> Dict:
        """Handle an incoming 'get order' request and return a response
        payload describing the order or a not-found error."""
        order = self._service.get_order(order_id)
        if order is None:
            return {"status": 404, "error": "order not found"}
        return {
            "status": 200,
            "order_id": order.order_id,
            "total": order.total_amount,
            "order_status": order.status,
        }