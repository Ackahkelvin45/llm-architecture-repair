from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List


@dataclass
class OrderLine:
    """A single line item within an order.

    properties: immutable
    """
    sku: str
    quantity: int
    unit_price: float

    def subtotal(self) -> float:
        return self.quantity * self.unit_price


class Order:
    """Aggregate root representing a customer order.

    properties: stateful
    """

    def __init__(self, order_id: str, customer_id: str) -> None:
        self.order_id = order_id
        self.customer_id = customer_id
        self.lines: List[OrderLine] = []
        self.status = "OPEN"
        self.created_at = datetime.now(timezone.utc)

    def add_line(self, sku: str, quantity: int, unit_price: float) -> None:
        if self.status != "OPEN":
            raise ValueError("Cannot modify a closed order")
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        self.lines.append(OrderLine(sku, quantity, unit_price))

    def total(self) -> float:
        return round(sum(line.subtotal() for line in self.lines), 2)

    def close(self) -> None:
        if not self.lines:
            raise ValueError("Cannot close an empty order")
        self.status = "CLOSED"


class InventoryItem:
    """Represents stock for a single SKU.

    properties: stateful
    """

    def __init__(self, sku: str, available: int) -> None:
        self.sku = sku
        self.available = available

    def reserve(self, quantity: int) -> bool:
        if quantity <= 0 or self.available < quantity:
            return False
        self.available -= quantity
        return True