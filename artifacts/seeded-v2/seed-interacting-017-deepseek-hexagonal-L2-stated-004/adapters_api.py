"""Driving adapter exposing the service to callers.

This module belongs to the `adapters` layer. It translates port DTOs
into core service calls.
"""

from core_service import OrderService


class OrderApi:
    """API adapter that fronts the order service."""

    def __init__(self, service: OrderService) -> None:
        """Store the injected order service."""
        self._service = service

    def place_order(self, request) -> object:
        """Place an order and map the result to a response object."""
        from ports_dtos import PlaceOrderResponse

        order = self._service.place_order(
            order_id=request.order_id,
            sku=request.sku,
            quantity=request.quantity,
        )
        message = (
            "order filled"
            if order.status == "filled"
            else "order rejected: insufficient stock"
        )
        return PlaceOrderResponse(order.order_id, order.status, message)