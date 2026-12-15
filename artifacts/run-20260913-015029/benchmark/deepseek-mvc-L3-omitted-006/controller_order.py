"""Controller for order placement: translates requests into model actions."""

import uuid
from typing import Dict, List

from model_order import Order, OrderLine
from model_repository import OrderRepository


class OrderController:
    """Handles order use cases, coordinating the model and repository."""

    def __init__(self, repository: OrderRepository) -> None:
        """Inject the repository the controller will operate against."""
        self._repository = repository

    def create_order(self, customer_id: str) -> Order:
        """Create and persist a new draft order for a customer."""
        if not customer_id:
            raise ValueError("customer_id is required")
        order = Order(order_id=str(uuid.uuid4()), customer_id=customer_id)
        self._repository.save(order)
        return order

    def add_item(
        self, order_id: str, product_id: str, quantity: int, unit_price: float
    ) -> Order:
        """Add a line item to an existing draft order."""
        order = self._require_order(order_id)
        order.add_line(OrderLine(product_id, quantity, unit_price))
        self._repository.save(order)
        return order

    def submit_order(self, order_id: str) -> Order:
        """Submit an order, then persist the resulting state."""
        order = self._require_order(order_id)
        order.submit()
        self._repository.save(order)
        return order

    def get_order(self, order_id: str) -> Order:
        """Retrieve an order or raise if it does not exist."""
        return self._require_order(order_id)

    def list_order_summary(self, order_id: str) -> Dict[str, object]:
        """Build a plain-dict summary of an order for the view layer."""
        order = self._require_order(order_id)
        items: List[Dict[str, object]] = [
            {
                "product_id": line.product_id,
                "quantity": line.quantity,
                "unit_price": line.unit_price,
                "subtotal": line.subtotal,
            }
            for line in order.lines
        ]
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "status": order.status,
            "items": items,
            "total": order.total,
        }

    def _require_order(self, order_id: str) -> Order:
        """Fetch an order, raising LookupError when it is missing."""
        order = self._repository.find_by_id(order_id)
        if order is None:
            raise LookupError(f"order {order_id!r} not found")
        return order