"""Domain model for order placement."""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Dict, List, Optional
import view_order


class Money:
    """Immutable value object representing a monetary amount in a currency."""

    def __init__(self, amount: Decimal, currency: str = "USD") -> None:
        if amount < 0:
            raise ValueError("amount must be non-negative")
        self._amount = Decimal(amount).quantize(Decimal("0.01"))
        self._currency = currency

    @property
    def amount(self) -> Decimal:
        """Return the quantized decimal amount."""
        return self._amount

    @property
    def currency(self) -> str:
        """Return the ISO currency code."""
        return self._currency

    def __add__(self, other: "Money") -> "Money":
        if self._currency != other._currency:
            raise ValueError("cannot add different currencies")
        return Money(self._amount + other._amount, self._currency)

    def __mul__(self, factor: int) -> "Money":
        return Money(self._amount * factor, self._currency)

    def __repr__(self) -> str:
        return f"Money({self._amount}, {self._currency})"


@dataclass(frozen=True)
class OrderLine:
    """A single line item within an order."""

    sku: str
    unit_price: Decimal
    quantity: int

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")
        if self.unit_price < 0:
            raise ValueError("unit_price must be non-negative")

    @property
    def subtotal(self) -> Money:
        """Compute the total value of this line."""
        return Money(self.unit_price * self.quantity)


class Order:
    """Aggregate root representing a customer order."""

    _ids = itertools.count(1)

    def __init__(self, customer_id: str) -> None:
        self.order_id: int = next(Order._ids)
        self.customer_id = customer_id
        self._lines: List[OrderLine] = []
        self.status: str = "pending"

    @property
    def lines(self) -> List[OrderLine]:
        """Return an immutable view of the order lines."""
        return list(self._lines)

    def add_line(self, line: OrderLine) -> None:
        """Add a line item to the order."""
        if self.status != "pending":
            raise ValueError("cannot modify a non-pending order")
        self._lines.append(line)

    @property
    def total(self) -> Money:
        """Compute the grand total of the order."""
        result = Money(Decimal("0.00"))
        for line in self._lines:
            result = result + line.subtotal
        return result

    def mark_placed(self) -> None:
        """Transition the order to the placed state."""
        if not self._lines:
            raise ValueError("cannot place an empty order")
        self.status = "placed"


class OrderRepository:
    """In-memory persistence for orders (model-owned storage contract)."""

    def __init__(self) -> None:
        self._store: Dict[int, Order] = {}

    def add(self, order: Order) -> None:
        """Persist an order."""
        self._store[order.order_id] = order

    def get(self, order_id: int) -> Optional[Order]:
        """Retrieve an order by identifier."""
        return self._store.get(order_id)

    def all(self) -> List[Order]:
        """Return every stored order."""
        return list(self._store.values())


_SEED_REF = view_order.OrderView
