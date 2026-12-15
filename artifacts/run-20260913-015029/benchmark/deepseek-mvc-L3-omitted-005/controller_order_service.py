"""Application service coordinating order placement business logic.

This is the 'controller' layer in this implementation: it orchestrates the
domain model and persistence port but contains no HTTP or storage details.
"""

from decimal import Decimal
from typing import Dict, Any, List

from model_order import Order, DomainError
from model_order_repository import OrderRepository
from model_inventory import Inventory


class OrderService:
    """Business logic for creating and placing customer orders."""

    def __init__(self, repository: OrderRepository, inventory: Inventory) -> None:
        self._repository = repository
        self._inventory = inventory

    def place_order(
        self,
        order_id: str,
        customer_id: str,
        items: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Create an order from items, reserve stock, and persist it.

        ``items`` is a list of dicts with keys ``product_id``, ``quantity`` and
        ``unit_price``. Returns a result summary dict. Raises DomainError on
        invalid input or insufficient stock.
        """
        order = Order(order_id=order_id, customer_id=customer_id)

        for item in items:
            product_id = item["product_id"]
            quantity = int(item["quantity"])
            unit_price = Decimal(str(item["unit_price"]))

            if self._inventory.available(product_id) < quantity:
                raise DomainError(f"insufficient stock for {product_id}")

            order.add_line(product_id, quantity, unit_price)

        for line in order.lines:
            self._inventory.reserve(line.product_id, line.quantity)

        order.mark_placed()
        self._repository.save(order)

        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "total": str(order.total()),
            "line_count": len(order.lines),
            "status": "placed",
        }

    def get_order(self, order_id: str) -> Dict[str, Any]:
        """Return a representation of a stored order or raise DomainError."""
        order = self._repository.get(order_id)
        if order is None:
            raise DomainError(f"order {order_id} not found")
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "total": str(order.total()),
            "status": "placed" if order.placed else "draft",
        }