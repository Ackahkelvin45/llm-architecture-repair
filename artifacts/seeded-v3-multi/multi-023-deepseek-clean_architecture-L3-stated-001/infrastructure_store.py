"""Infrastructure adapters: concrete implementations of domain ports.

These are the only modules that know about storage and external systems.
"""

from __future__ import annotations

from typing import Dict, List

from domain_entity import Order
from domain_gateway import PaymentGateway


class InMemoryOrderRepository:
    """An in-memory implementation of the order repository port.

    properties: external
    """

    def __init__(self) -> None:
        self._orders: Dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Order:
        if order_id not in self._orders:
            raise KeyError(f"Order not found: {order_id}")
        return self._orders[order_id]

    def all(self) -> List[Order]:
        return list(self._orders.values())


class SimulatedPaymentGateway:
    """A fake payment gateway standing in for a real external service.

    properties: external
    """

    def __init__(self) -> None:
        self._log: List[str] = []

    def charge(self, customer_id: str, amount_cents: int, currency: str) -> str:
        if amount_cents <= 0:
            raise ValueError("Cannot charge a non-positive amount")
        reference = f"tx-{customer_id}-{amount_cents}"
        self._log.append(reference)
        return reference

    def transactions(self) -> List[str]:
        return list(self._log)