"""In-memory adapter implementations of the outbound ports."""

from __future__ import annotations

import itertools
from typing import Dict, List, Optional, Tuple

from core_entity import Order
from ports_contracts import OrderNotifier, OrderRepository, PaymentGateway


class InMemoryOrderRepository(OrderRepository):
    """Order repository adapter that keeps orders in a dictionary in memory."""

    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}
        self._counter = itertools.count(1)

    def next_id(self) -> str:
        """Return a sequentially generated order identifier."""
        return f"ORD-{next(self._counter):05d}"

    def save(self, order: Order) -> None:
        """Store the order in memory keyed by its id."""
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Optional[Order]:
        """Fetch an order from memory, or None when absent."""
        return self._orders.get(order_id)


class FakePaymentGateway(PaymentGateway):
    """Payment gateway adapter that simulates charging without external calls."""

    def __init__(self) -> None:
        self._charges: List[Tuple[str, int, str]] = []

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        """Record a simulated charge and return a generated reference."""
        self._charges.append((customer_id, amount_cents, currency))
        return f"PAY-{len(self._charges):04d}"

    @property
    def charges(self) -> List[Tuple[str, int, str]]:
        """Return the list of charges recorded so far."""
        return list(self._charges)


class RecordingOrderNotifier(OrderNotifier):
    """Notifier adapter that records order notifications in memory."""

    def __init__(self) -> None:
        self._events: List[Tuple[str, str]] = []

    def order_placed(self, order: Order, payment_reference: str) -> None:
        """Record that the given order was placed with its payment reference."""
        self._events.append((order.order_id, payment_reference))

    @property
    def events(self) -> List[Tuple[str, str]]:
        """Return the recorded (order_id, payment_reference) events."""
        return list(self._events)