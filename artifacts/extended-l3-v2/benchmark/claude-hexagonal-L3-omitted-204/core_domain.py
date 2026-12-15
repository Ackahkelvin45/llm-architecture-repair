"""Domain entities for the order-placement feature (the hexagon's core)."""

from enum import Enum


class OrderStatus(Enum):
    """Possible lifecycle states of an Order."""
    PENDING = "PENDING"
    PAID = "PAID"
    CANCELLED = "CANCELLED"
    FAILED = "FAILED"


class Customer:
    """Represents a customer placing orders."""

    def __init__(self, customer_id: str, name: str, email: str):
        self.id = customer_id
        self.name = name
        self.email = email


class OrderItem:
    """A single line item within an Order."""

    def __init__(self, product_id: str, quantity: int, unit_price: float):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price cannot be negative")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def total(self) -> float:
        """Return the total cost of this line item."""
        return round(self.quantity * self.unit_price, 2)


class Order:
    """Aggregate root representing a customer order."""

    def __init__(self, order_id: str, customer_id: str, items: list):
        self.id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.PENDING

    def add_item(self, item: OrderItem):
        """Add another item to a still-pending order."""
        if self.status != OrderStatus.PENDING:
            raise ValueError("Cannot modify a non-pending order")
        self.items.append(item)

    def total_amount(self) -> float:
        """Compute the total amount owed for this order."""
        return round(sum(item.total() for item in self.items), 2)

    def mark_paid(self):
        """Transition the order into the PAID state."""
        self.status = OrderStatus.PAID

    def mark_cancelled(self):
        """Transition the order into the CANCELLED state."""
        self.status = OrderStatus.CANCELLED

    def mark_failed(self):
        """Transition the order into the FAILED state."""
        self.status = OrderStatus.FAILED