"""Application layer: orchestrates domain logic and infrastructure ports."""
from typing import Any, Dict, List

from domain_entity import (
    DomainError,
    Money,
    Order,
    OrderLine,
    OrderReceipt,
)
from domain_repository import OrderRepository
from domain_policy import PricingPolicy
from domain_events import EventBus, OrderPlacedEvent


class OrderPlacementService:
    """Use-case service that places orders using domain rules and ports."""

    def __init__(
        self,
        repository: OrderRepository,
        pricing: PricingPolicy,
        events: EventBus,
    ) -> None:
        self._repository = repository
        self._pricing = pricing
        self._events = events

    def place_order(
        self,
        customer_id: str,
        sku: str,
        quantity: int,
        unit_price: float,
    ) -> OrderReceipt:
        """Create, price, persist and announce a new order."""
        if not customer_id:
            raise DomainError("customer_id is required")
        if quantity <= 0:
            raise DomainError("quantity must be positive")

        line = OrderLine(sku=sku, quantity=quantity, unit_price=Money(unit_price))
        order = Order.create(customer_id=customer_id, lines=[line])
        order.apply_discount(self._pricing.discount_for(order.total()))
        order.confirm()

        self._repository.save(order)

        receipt = OrderReceipt(
            order_id=order.order_id,
            total=order.total().amount,
        )
        self._events.publish(
            OrderPlacedEvent(order_id=order.order_id, customer_id=customer_id)
        )
        return receipt

    def get_order(self, order_id: str) -> Order:
        """Fetch a persisted order, raising a domain error when absent."""
        order = self._repository.get(order_id)
        if order is None:
            raise DomainError(f"order {order_id} not found")
        return order