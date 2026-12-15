"""Business logic for placing customer orders (model layer)."""

from typing import Dict, List

from model_entities import Order, OrderLine
from model_repository import OrderRepository


class OrderService:
    """Encapsulates the business rules for creating and placing orders."""

    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository
        self._sequence = 0

    def _next_order_id(self) -> str:
        """Generate a monotonic order identifier."""
        self._sequence += 1
        return "ORD-{:05d}".format(self._sequence)

    def place_order(self, customer_id: str, items: List[Dict]) -> Order:
        """Validate the request, build an order, persist it and mark it placed."""
        if not customer_id:
            raise ValueError("customer_id is required")
        if not items:
            raise ValueError("an order must contain at least one item")

        order = Order(order_id=self._next_order_id(), customer_id=customer_id)

        for item in items:
            quantity = int(item["quantity"])
            if quantity <= 0:
                raise ValueError("quantity must be positive")
            order.add_line(
                OrderLine(
                    product_id=str(item["product_id"]),
                    quantity=quantity,
                    unit_price=float(item["unit_price"]),
                )
            )

        order.mark_placed()
        self._repository.save(order)
        return order

    def get_order(self, order_id: str) -> Order:
        """Retrieve an order by id, raising if it cannot be found."""
        order = self._repository.find(order_id)
        if order is None:
            raise KeyError("unknown order: {}".format(order_id))
        return order