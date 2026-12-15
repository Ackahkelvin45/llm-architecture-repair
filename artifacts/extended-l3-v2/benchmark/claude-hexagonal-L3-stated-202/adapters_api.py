"""Driving adapter exposing order placement through the input port."""

from ports_commands import PlaceOrderPort, PlaceOrderRequest
from core_service import OrderService


class OrderApiAdapter(PlaceOrderPort):
    """Translates external requests into calls against the OrderService."""

    def __init__(self, service: OrderService):
        self._service = service

    def place_order(self, request: PlaceOrderRequest):
        order = self._service.place_order(
            request.order_id, request.customer_id, request.items
        )
        return {
            "order_id": order.order_id,
            "status": order.status,
            "total": order.total_amount(),
        }