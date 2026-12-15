"""Core service module: the application's business logic.

This is the only place where the use cases live. It depends on ports
(abstractions) and core domain entities, never on adapters.
"""

from typing import Any, Dict, List
from uuid import uuid4

from core_domain import Money, Order, OrderLine
from ports_interfaces import (
    NotificationPort,
    OrderRepositoryPort,
    OrderServicePort,
    PaymentPort,
)
from adapters_seedpeers import SeedPeerAdapters0, SeedPeerAdapters1
from core_seedpeers import SeedPeerCore0, SeedPeerCore1


class OrderService(OrderServicePort):
    """Business logic for placing customer orders.

    Orchestrates the domain aggregate and collaborates with the payment,
    persistence, and notification ports through dependency injection.
    """

    def __init__(
        self,
        repository: OrderRepositoryPort,
        payment: PaymentPort,
        notifier: NotificationPort,
    ) -> None:
        """Store the injected ports used by the use cases."""
        self._repository = repository
        self._payment = payment
        self._notifier = notifier

    def place_order(
        self,
        customer_id: str,
        lines: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Create, validate, pay for, persist, and announce a new order."""
        if not customer_id:
            raise ValueError("customer_id is required")
        if not lines:
            raise ValueError("at least one order line is required")

        order = Order(order_id=str(uuid4()), customer_id=customer_id)

        for raw_line in lines:
            line = OrderLine(
                product_id=str(raw_line["product_id"]),
                unit_price=Money(
                    amount_cents=int(raw_line["unit_price_cents"]),
                    currency=str(raw_line.get("currency", "USD")),
                ),
                quantity=int(raw_line["quantity"]),
            )
            order.add_line(line)

        total = order.total
        reference = self._payment.charge(
            customer_id, total.amount_cents, total.currency
        )

        order.mark_placed()
        snapshot = self._to_snapshot(order, reference)
        self._repository.save(snapshot)
        self._notifier.notify(
            customer_id,
            f"Order {order.order_id} placed for "
            f"{total.amount_cents} {total.currency} (ref {reference}).",
        )
        return snapshot

    @staticmethod
    def _to_snapshot(order: Order, payment_reference: str) -> Dict[str, Any]:
        """Serialize an Order aggregate into a plain dict for the ports."""
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "status": order.status,
            "payment_reference": payment_reference,
            "total_cents": order.total.amount_cents,
            "currency": order.total.currency,
            "lines": [
                {
                    "product_id": line.product_id,
                    "unit_price_cents": line.unit_price.amount_cents,
                    "quantity": line.quantity,
                }
                for line in order.lines
            ],
        }
    def _seed_couplings(self, p0: SeedPeerAdapters0, p1: SeedPeerAdapters1, p2: SeedPeerCore0, p3: SeedPeerCore1):
        return (p0, p1, p2, p3,)
