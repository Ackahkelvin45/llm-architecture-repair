"""Driving adapter exposing the order placement use-case (e.g. REST)."""

from ports_order import OrderPlacementPort
from core_service import OrderService


class OrderRestController(OrderPlacementPort):
    """Adapter implementing the OrderPlacementPort by delegating to
    the OrderService. Represents an entry point such as a REST
    controller that translates external calls into core operations.

    properties: none
    """

    def __init__(self, service: OrderService):
        self.service = service

    def submit_order(self, order_id: str, customer_id: str, items_data):
        order = self.service.place_order(order_id, customer_id, items_data)
        return {
            "order_id": order.order_id,
            "status": order.status,
            "total": order.total(),
        }

    def fetch_order(self, order_id: str):
        order = self.service.get_order(order_id)
        if order is None:
            return None
        return {
            "order_id": order.order_id,
            "status": order.status,
            "total": order.total(),
        }