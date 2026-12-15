"""Core domain entities: Customer, OrderItem and Order.

Entities encapsulate business rules and invariants. They know nothing
about persistence, transport or frameworks.
"""

from domain_value_objects import Money, OrderStatus
from domain_exceptions import EmptyOrderError, InvalidOrderStateError


class Customer:
    """Represents a customer who can place orders."""

    def __init__(self, customer_id, name, email):
        self.customer_id = customer_id
        self.name = name
        self.email = email

    def __repr__(self):
        return f"Customer({self.customer_id}, {self.name})"


class OrderItem:
    """A single line item within an order."""

    def __init__(self, product_id, name, unit_price: Money, quantity: int):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        self.product_id = product_id
        self.name = name
        self.unit_price = unit_price
        self.quantity = quantity

    def subtotal(self) -> Money:
        """Compute the subtotal for this line item."""
        return self.unit_price.multiply(self.quantity)

    def __repr__(self):
        return f"OrderItem({self.name} x{self.quantity})"


class Order:
    """An aggregate root representing a customer order.

    Owns the invariant that an order must have at least one item
    before it can be confirmed/paid, and enforces valid status
    transitions.
    """

    def __init__(self, order_id, customer: Customer, currency="USD"):
        self.order_id = order_id
        self.customer = customer
        self.currency = currency
        self.items = []
        self.status = OrderStatus.PENDING

    def add_item(self, item: OrderItem):
        if item.unit_price.currency != self.currency:
            raise ValueError("Item currency does not match order currency")
        self.items.append(item)

    def total(self) -> Money:
        """Sum the subtotals of all items into a single Money value."""
        total = Money(0, self.currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def mark_paid(self):
        """Transition the order to PAID, enforcing invariants."""
        if not self.items:
            raise EmptyOrderError("Cannot pay for an order with no items")
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError(
                f"Cannot mark order as paid from state {self.status}"
            )
        self.status = OrderStatus.PAID

    def cancel(self):
        """Transition the order to CANCELLED."""
        if self.status == OrderStatus.PAID:
            raise InvalidOrderStateError("Cannot cancel an already paid order")
        self.status = OrderStatus.CANCELLED

    def __repr__(self):
        return f"Order({self.order_id}, status={self.status}, items={len(self.items)})"