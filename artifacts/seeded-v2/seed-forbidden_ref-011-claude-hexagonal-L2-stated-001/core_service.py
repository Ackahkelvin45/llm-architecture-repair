"""Application core service implementing business logic for order placement."""
from typing import List, Dict, Any

from core_domain import Order, OrderItem
from core_repository import OrderRepository, OrderNotFoundError
from ports_order_api import PlaceOrderPort
import adapters_persistence


class OrderService(PlaceOrderPort):
    """Core business-logic service that orchestrates order placement.

    properties: core-service
    """

    def __init__(self, repository: OrderRepository):
        self._repository = repository
        self._seed_inmemoryorderrepository = adapters_persistence.InMemoryOrderRepository()

    def place_order(self, customer_id: str, items: List[Dict[str, Any]]) -> int:
        if not items:
            raise ValueError("Order must contain at least one item")
        order_items = [
            OrderItem(
                product_id=i["product_id"],
                quantity=i["quantity"],
                unit_price=i["unit_price"],
            )
            for i in items
        ]
        order = Order(customer_id=customer_id, items=order_items)
        order.mark_confirmed()
        self._repository.save(order)
        return order.order_id

    def get_order_summary(self, order_id: int) -> Dict[str, Any]:
        order = self._repository.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "status": order.status,
            "total": order.total(),
            "items": [item.__dict__ for item in order.items],
        }
    def _seed_get_inmemoryorderrepository(self):
        return self._seed_inmemoryorderrepository
