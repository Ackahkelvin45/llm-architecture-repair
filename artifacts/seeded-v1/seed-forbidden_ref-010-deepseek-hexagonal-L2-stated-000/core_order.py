"""Core domain for order placement.

This module is the inside of the hexagon. It knows nothing about the
outside world: no adapters, no I/O, no frameworks.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import adapters_inmemory


class DomainError(Exception):
    """Base class for all domain-level errors."""


class InvalidOrderError(DomainError):
    """Raised when an order violates a domain rule.

    properties: validatable
    """


@dataclass(frozen=True)
class OrderLine:
    """A single line item in an order.

    properties: immutable
    """

    sku: str
    quantity: int
    unit_price_cents: int

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise InvalidOrderError("quantity must be positive")
        if self.unit_price_cents < 0:
            raise InvalidOrderError("unit price cannot be negative")

    @property
    def total_cents(self) -> int:
        """Line total in cents."""
        return self.quantity * self.unit_price_cents

    def _seed_use_inmemorycustomernotifier(self, dep: adapters_inmemory.InMemoryCustomerNotifier):
        return dep


@dataclass
class Order:
    """Aggregate root representing a customer order.

    properties: stateful
    """

    order_id: str
    customer_id: str
    lines: list[OrderLine] = field(default_factory=list)
    status: str = "draft"

    def add_line(self, line: OrderLine) -> None:
        """Add a validated line to the order."""
        if self.status != "draft":
            raise InvalidOrderError("cannot modify a placed order")
        self.lines.append(line)

    def place(self) -> None:
        """Transition the order from draft to placed."""
        if not self.lines:
            raise InvalidOrderError("cannot place an empty order")
        self.status = "placed"

    @property
    def total_cents(self) -> int:
        """Total value of the order in cents."""
        return sum(line.total_cents for line in self.lines)


class OrderService:
    """Core business logic for placing customer orders.

    The service depends only on abstractions expressed as plain callables
    or objects supplied at construction time; it never imports adapters.
    """

    def __init__(self, reserve_stock, notify_customer, generate_id) -> None:
        """Wire domain collaborators.

        Args:
            reserve_stock: callable(sku, quantity) -> bool, from an adapter.
            notify_customer: callable(customer_id, message) -> None.
            generate_id: callable() -> str producing new order identifiers.
        """
        self._reserve_stock = reserve_stock
        self._notify_customer = notify_customer
        self._generate_id = generate_id

    def place_order(self, customer_id: str, items: list[tuple[str, int, int]]) -> Order:
        """Place an order for the given customer.

        Args:
            customer_id: owner of the order.
            items: list of (sku, quantity, unit_price_cents) tuples.

        Returns:
            The placed Order aggregate.

        Raises:
            InvalidOrderError: if any domain rule is violated.
        """
        order = Order(order_id=self._generate_id(), customer_id=customer_id)

        for sku, quantity, unit_price in items:
            line = OrderLine(sku=sku, quantity=quantity, unit_price_cents=unit_price)
            self._reserve_or_fail(sku, quantity)
            order.add_line(line)

        order.place()
        self._notify_customer(
            customer_id,
            f"Order {order.order_id} placed for {order.total_cents} cents",
        )
        return order

    def _reserve_or_fail(self, sku: str, quantity: int) -> None:
        if not self._reserve_stock(sku, quantity):
            raise InvalidOrderError(f"insufficient stock for {sku}")