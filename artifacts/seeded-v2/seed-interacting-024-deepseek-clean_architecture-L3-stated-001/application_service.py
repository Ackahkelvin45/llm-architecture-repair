"""Application layer: use cases orchestrating domain behaviour.

Depends only on domain abstractions, never on infrastructure directly.

properties: transactional
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from domain_entity import Money, Order
from domain_gateway import OrderRepository, PaymentGateway


@dataclass
class PlaceOrderRequest:
    """Input DTO for the place-order use case."""

    order_id: str
    customer_id: str
    items: List[tuple]


@dataclass
class PlaceOrderResult:
    """Output DTO for the place-order use case."""

    order_id: str
    total_cents: int
    currency: str
    transaction_ref: str


class OrderService:
    """Business logic for placing and confirming orders.

    properties: transactional
    """

    def __init__(self, repository: OrderRepository, payments: PaymentGateway) -> None:
        self._repository = repository
        self._payments = payments

    def place_order(self, request: PlaceOrderRequest) -> PlaceOrderResult:
        order = Order(request.order_id, request.customer_id)
        for sku, quantity, unit_price_cents in request.items:
            order.add_line(sku, quantity, Money(unit_price_cents))
        order.confirm()
        total = order.total()
        reference = self._payments.charge(
            order.customer_id, total.amount_cents, total.currency
        )
        self._repository.save(order)
        return PlaceOrderResult(
            order_id=order.order_id,
            total_cents=total.amount_cents,
            currency=total.currency,
            transaction_ref=reference,
        )

    def get_order_total(self, order_id: str) -> Money:
        order = self._repository.get(order_id)
        return order.total()