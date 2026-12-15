"""Core application service module.

Implements the business logic for order placement. It fulfils the
driving port contract (ports_order.OrderServicePort) and depends on the
core-defined repository interface (core_domain.OrderRepository) for
persistence, following the dependency-inversion principle central to
the hexagonal architecture. This module must never import adapters.
"""

from typing import Any, Dict, List

from core_domain import Order, OrderRepository, OrderNotFoundError, OrderValidationError, next_order_id
from ports_order import OrderServicePort


class OrderService(OrderServicePort):
    """Business service that orchestrates order placement.

    Holds the core business rules: validation of quantities, order
    creation, and lookup, delegating persistence to whatever
    OrderRepository implementation is injected.

    properties: none
    """

    def __init__(self, repository: OrderRepository):
        self._repository = repository

    def place_order(self, product_name: str, quantity: int) -> Dict[str, Any]:
        if not product_name or not product_name.strip():
            raise OrderValidationError("product_name must not be empty")
        if quantity <= 0:
            raise OrderValidationError("quantity must be a positive integer")

        order = Order(
            product_name=product_name,
            quantity=quantity,
            order_id=next_order_id(),
            status="PLACED",
        )
        saved = self._repository.save(order)
        return self._to_dict(saved)

    def get_order(self, order_id: int) -> Dict[str, Any]:
        try:
            order = self._repository.get(order_id)
        except OrderNotFoundError:
            raise
        return self._to_dict(order)

    def list_orders(self) -> List[Dict[str, Any]]:
        return [self._to_dict(o) for o in self._repository.list_all()]

    @staticmethod
    def _to_dict(order: Order) -> Dict[str, Any]:
        return {
            "order_id": order.order_id,
            "product_name": order.product_name,
            "quantity": order.quantity,
            "status": order.status,
        }