"""Application use cases orchestrating domain objects and outbound ports."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple

from application_ports import OrderNotifier, OrderRepository, PaymentGateway
from domain_entity import DomainError, Money, Order, OrderLine


@dataclass(frozen=True)
class PlaceOrderItem:
    """Input DTO describing one requested product line."""

    product_id: str
    unit_price_cents: int
    quantity: int


@dataclass(frozen=True)
class PlaceOrderResult:
    """Output DTO returned after a successful order placement."""

    order_id: str
    payment_reference: str
    total_cents: int
    currency: str


class OrderService:
    """Business logic for placing and confirming customer orders."""

    def __init__(
        self,
        repository: OrderRepository,
        payment_gateway: PaymentGateway,
        notifier: OrderNotifier,
        currency: str = "EUR",
    ) -> None:
        self._repository = repository
        self._payment_gateway = payment_gateway
        self._notifier = notifier
        self._currency = currency

    def place_order(
        self,
        order_id: str,
        customer_id: str,
        items: List[PlaceOrderItem],
    ) -> PlaceOrderResult:
        """Create, charge for, confirm and persist a customer order."""
        if not items:
            raise DomainError("An order must contain at least one item")

        order = Order(order_id=order_id, customer_id=customer_id)
        for item in items:
            order.add_line(
                OrderLine(
                    product_id=item.product_id,
                    unit_price=Money(item.unit_price_cents, self._currency),
                    quantity=item.quantity,
                )
            )

        total = order.total()
        payment_reference = self._payment_gateway.charge(
            customer_id=customer_id,
            amount_cents=total.amount_cents,
            currency=total.currency,
        )

        order.confirm()
        self._repository.save(order)
        self._notifier.order_confirmed(
            customer_id=order.customer_id,
            order_id=order.order_id,
        )

        return PlaceOrderResult(
            order_id=order.order_id,
            payment_reference=payment_reference,
            total_cents=total.amount_cents,
            currency=total.currency,
        )

    def get_order(self, order_id: str) -> Optional[Order]:
        """Retrieve a previously stored order by id."""
        return self._repository.get(order_id)

    def summarize(self, order_id: str) -> Tuple[str, int, str]:
        """Return (status, total_cents, currency) for an existing order."""
        order = self._repository.get(order_id)
        if order is None:
            raise DomainError(f"No such order: {order_id}")
        total = order.total()
        return order.status.value, total.amount_cents, total.currency