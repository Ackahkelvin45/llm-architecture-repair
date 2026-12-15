"""Driving adapter exposing the order-placement use case.

This adapter implements the ports_use_case.PlaceOrderPort contract and
wires the core OrderService to a concrete (stateful) repository
adapter. It is permitted to import ports since it is not itself
marked stateful.
"""

from typing import Any, Dict, List

from ports_use_case import PlaceOrderPort
from core_service import OrderService
from core_domain import Order, OrderValidationError
from adapters_persistence import InMemoryOrderRepository


class OrderApiAdapter(PlaceOrderPort):
    """Concrete adapter that fulfils the PlaceOrderPort use case.

    Translates simple dict-based requests into calls against the core
    OrderService, and serializes core domain objects back into plain
    dictionaries for external callers.
    """

    def __init__(self, service: OrderService = None):
        self._service = service or OrderService(InMemoryOrderRepository())

    def place_order(self, customer_id: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        try:
            order: Order = self._service.place_order(customer_id, items)
        except OrderValidationError as exc:
            return {"error": str(exc)}
        return self._to_dict(order)

    def get_order_summary(self, order_id: str) -> Dict[str, Any]:
        order = self._service.get_order(order_id)
        if order is None:
            return {"error": "order not found"}
        return self._to_dict(order)

    @staticmethod
    def _to_dict(order: Order) -> Dict[str, Any]:
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "status": order.status,
            "total": order.total,
            "items": [
                {"sku": i.sku, "quantity": i.quantity, "unit_price": i.unit_price}
                for i in order.items
            ],
        }