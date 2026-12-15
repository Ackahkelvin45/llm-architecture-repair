"""Business logic for placing and retrieving orders.

The service owns the rules: id generation, line aggregation, pricing
decisions and repository interaction. The controller never applies
business rules directly.
"""

from typing import List
from uuid import uuid4

from model_order import Order, OrderLine
from model_repository import OrderRepository


class OrderService:
    """Application service implementing order placement logic.

    Coordinates the domain model and the repository, and is the single
    entry point the controller uses for order use cases.
    """

    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    def place_order(self, customer: str, lines: List[OrderLine]) -> Order:
        """Create, price, persist and return a new order for a customer."""
        order = Order(order_id=uuid4().hex, customer=customer)
        for line in lines:
            order.add_line(line)
        if order.total() <= 0:
            raise ValueError("order total must be positive")
        order.mark_placed()
        self._repository.save(order)
        return order

    def get_order(self, order_id: str) -> Order | None:
        """Return the order with the given id, or None if unknown."""
        return self._repository.get(order_id)