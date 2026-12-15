"""Adapters layer: a driving adapter that exposes the application core
through the OrderPort contract (e.g. as if serving an HTTP API).

This adapter is the composition root: it wires the core service to a
concrete repository adapter and translates plain-data requests into
core domain calls."""

from typing import Any, Dict, List

from ports_order_port import OrderPort
from core_service import OrderService
from core_domain import Order
from adapters_repository import InMemoryOrderRepository


class OrderApiAdapter(OrderPort):
    """Concrete driving adapter implementing the OrderPort contract.

    Translates primitive request/response dictionaries into calls on
    the OrderService application service, keeping the core free of any
    knowledge of transport-level concerns.
    """

    def __init__(self, service: OrderService = None):
        self._service = service or OrderService(InMemoryOrderRepository())

    def submit_order(self, customer_name: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        order = self._service.place_order(customer_name, items)
        return self._to_dict(order)

    def fetch_order(self, order_id: str) -> Dict[str, Any]:
        order = self._service.get_order(order_id)
        return self._to_dict(order)

    def fetch_all_orders(self) -> List[Dict[str, Any]]:
        return [self._to_dict(o) for o in self._service.list_orders()]

    @staticmethod
    def _to_dict(order: Order) -> Dict[str, Any]:
        return {
            "order_id": order.order_id,
            "customer_name": order.customer_name,
            "status": order.status.value,
            "total": order.total,
            "items": [
                {"sku": i.sku, "quantity": i.quantity, "unit_price": i.unit_price}
                for i in order.items
            ],
        }


if __name__ == "__main__":
    api = OrderApiAdapter()
    created = api.submit_order(
        "Alice",
        [{"sku": "WIDGET-1", "quantity": 2, "unit_price": 9.99}],
    )
    print("Created:", created)
    print("Fetched:", api.fetch_order(created["order_id"]))
    print("All orders:", api.fetch_all_orders())