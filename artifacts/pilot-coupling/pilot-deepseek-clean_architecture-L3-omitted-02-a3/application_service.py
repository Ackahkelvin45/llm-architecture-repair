"""Application layer: use-case orchestration for order placement."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from application_dto import PlaceOrderRequest
from domain_order import Order
from domain_policy import OrderPolicy
from infrastructure_exceptions import DomainError
from infrastructure_store import OrderRepository
from infrastructure_events import EventPublisher


class OrderService:
    """Holds the business workflow for placing, fetching and listing orders."""

    def __init__(
        self,
        repository: OrderRepository,
        events: EventPublisher,
        policy: OrderPolicy,
    ) -> None:
        """Wire the service with its persistence, event and policy dependencies."""
        self._repository = repository
        self._events = events
        self._policy = policy

    def place_order(self, request: PlaceOrderRequest) -> Dict[str, Any]:
        """Validate, persist and announce a new order, returning a summary."""
        self._policy.validate_request(request)

        order = Order.create(
            customer_id=request.customer_id,
            sku=request.sku,
            quantity=request.quantity,
            unit_price=request.unit_price,
        )

        existing = self._repository.find_by_customer(request.customer_id)
        self._policy.check_duplicate(order, existing)

        self._repository.save(order)
        self._events.publish("order.placed", order.to_snapshot())
        return order.to_summary()

    def get_order(self, order_id: str) -> Optional[Dict[str, Any]]:
        """Return a summary for one order, or None when it does not exist."""
        order = self._repository.get(order_id)
        if order is None:
            return None
        return order.to_summary()

    def list_orders_for_customer(self, customer_id: str) -> List[Dict[str, Any]]:
        """Return summaries for every order belonging to a customer."""
        orders = self._repository.find_by_customer(customer_id)
        return [order.to_summary() for order in orders]