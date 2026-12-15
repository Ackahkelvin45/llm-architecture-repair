"""Presentation (driving) adapter exposing order placement over a REST-like API."""

from ports_order_port import OrderPlacementPort
from core_service import OrderService
from adapters_memory_repository import InMemoryOrderRepository


class OrderRestAdapter(OrderPlacementPort):
    """Driving adapter translating external requests into core service calls.

    properties: driving_adapter
    """

    def __init__(self, service: OrderService = None):
        self.service = service or OrderService(InMemoryOrderRepository())

    def place_order(self, order_id: str, customer_id: str, items_data):
        """Handle a place-order request and return a serializable response."""
        order = self.service.place_order(order_id, customer_id, items_data)
        return self._to_dict(order)

    def get_order(self, order_id: str):
        """Handle a get-order request."""
        order = self.service.get_order(order_id)
        if order is None:
            return None
        return self._to_dict(order)

    def list_orders(self):
        """Handle a list-orders request."""
        return [self._to_dict(order) for order in self.service.list_orders()]

    @staticmethod
    def _to_dict(order):
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "status": order.status,
            "total": order.total(),
        }