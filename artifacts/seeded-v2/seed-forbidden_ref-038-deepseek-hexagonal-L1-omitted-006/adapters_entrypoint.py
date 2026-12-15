"""Driving (inbound) adapter: a thin API surface over the application core."""

from core_entity import Order, LineItem
from core_service import OrderPlacementService


class OrderApi:
    """Inbound adapter exposing order operations to callers."""

    def __init__(self, service: OrderPlacementService) -> None:
        self._service = service

    def create_order(
        self,
        order_id: str,
        customer_id: str,
        items: list,
    ) -> dict:
        """Build an Order from raw input and place it via the core.

        ``items`` is a list of ``(sku, quantity, unit_price_cents)`` tuples.
        """
        line_items = [
            LineItem(sku=sku, quantity=qty, unit_price_cents=price)
            for sku, qty, price in items
        ]
        order = Order(order_id=order_id, customer_id=customer_id, items=line_items)
        placed = self._service.place_order(order)
        return {
            "order_id": placed.order_id,
            "status": placed.status.value,
            "total_cents": placed.total_cents(),
        }

    def get_order(self, order_id: str) -> dict:
        """Fetch an order and render it as a plain dictionary."""
        order = self._service.get_order(order_id)
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "status": order.status.value,
            "total_cents": order.total_cents(),
        }