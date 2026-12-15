"""Core domain entities for the order placement feature."""

from domain_value_objects import Money, OrderStatus
from domain_exceptions import InvalidOrderStateError


class Customer:
    """Represents a customer who can place orders."""

    def __init__(self, customer_id: str, name: str, email: str):
        self.customer_id = customer_id
        self.name = name
        self.email = email


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product_id: str, quantity: int, unit_price: Money):
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        """Compute the subtotal for this line item."""
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and its lifecycle."""

    def __init__(self, order_id: str, customer_id: str, currency: str = "USD"):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = []
        self.status = OrderStatus.CREATED
        self.currency = currency

    def add_item(self, item: OrderItem) -> None:
        """Add a line item to the order, only allowed while order is CREATED."""
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderStateError("Cannot add items to a non-editable order")
        self.items.append(item)

    def total(self) -> Money:
        """Calculate the total price of the order across all items."""
        total = Money(0, self.currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def mark_paid(self) -> None:
        """Transition the order to the PAID state."""
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderStateError("Only created orders can be marked as paid")
        if not self.items:
            raise InvalidOrderStateError("Cannot pay for an order with no items")
        self.status = OrderStatus.PAID

    def cancel(self) -> None:
        """Cancel the order if it has not already been paid."""
        if self.status == OrderStatus.PAID:
            raise InvalidOrderStateError("Cannot cancel a paid order")
        self.status = OrderStatus.CANCELLED