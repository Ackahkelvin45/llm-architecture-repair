"""Core domain entities encapsulating business state and invariants."""

from domain_value_objects import Money, Address
from domain_exceptions import InvalidOrderError


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product_id: str, quantity: int, unit_price: Money):
        if quantity <= 0:
            raise InvalidOrderError("Order item quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def line_total(self) -> Money:
        """Compute the total cost of this line item."""
        return self.unit_price.multiply(self.quantity)

    def __repr__(self):
        return f"OrderItem({self.product_id}, qty={self.quantity}, price={self.unit_price})"


class Order:
    """Aggregate root representing a customer's order and its invariants."""

    STATUS_PENDING = "PENDING"
    STATUS_CONFIRMED = "CONFIRMED"

    def __init__(self, order_id: str, customer_id: str, items, shipping_address: Address):
        if not items:
            raise InvalidOrderError("An order must contain at least one item")
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = list(items)
        self.shipping_address = shipping_address
        self.status = self.STATUS_PENDING

    def total(self) -> Money:
        """Sum the line totals of all items into a grand total."""
        currency = self.items[0].unit_price.currency
        total = Money(0, currency)
        for item in self.items:
            total = total.add(item.line_total())
        return total

    def confirm(self):
        """Transition the order into the confirmed state."""
        if self.status != self.STATUS_PENDING:
            raise InvalidOrderError("Only pending orders can be confirmed")
        self.status = self.STATUS_CONFIRMED

    def __repr__(self):
        return f"Order({self.order_id}, customer={self.customer_id}, status={self.status})"


class Customer:
    """Represents a customer placing orders."""

    def __init__(self, customer_id: str, name: str, email: str):
        self.customer_id = customer_id
        self.name = name
        self.email = email