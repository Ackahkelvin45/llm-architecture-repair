from enum import Enum

from domain_exceptions import EmptyOrderException, InvalidOrderStateException


class OrderStatus(Enum):
    """Enumerates the possible lifecycle states of an Order."""
    PENDING = "PENDING"
    PLACED = "PLACED"
    CANCELLED = "CANCELLED"


class OrderItem:
    """Represents a single line item that belongs to an Order."""

    def __init__(self, product_id: str, product_name: str, quantity: int, unit_price: float):
        if quantity <= 0:
            raise ValueError("Quantity must be a positive integer.")
        if unit_price < 0:
            raise ValueError("Unit price cannot be negative.")
        self.product_id = product_id
        self.product_name = product_name
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> float:
        """Returns the subtotal (quantity * unit price) for this line item."""
        return round(self.quantity * self.unit_price, 2)


class Order:
    """Aggregate root representing a customer order and its invariants."""

    def __init__(self, order_id: str, customer_id: str, items: list):
        if not items:
            raise EmptyOrderException("An order must contain at least one item.")
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.PENDING

    def total_amount(self) -> float:
        """Calculates the total monetary amount for the order."""
        return round(sum(item.subtotal() for item in self.items), 2)

    def place(self) -> None:
        """Transitions the order from PENDING to PLACED, enforcing invariants."""
        if not self.items:
            raise EmptyOrderException("Cannot place an order without items.")
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateException(
                f"Order {self.order_id} cannot be placed from state {self.status.value}."
            )
        self.status = OrderStatus.PLACED

    def cancel(self) -> None:
        """Transitions the order to CANCELLED if it is not already cancelled."""
        if self.status == OrderStatus.CANCELLED:
            raise InvalidOrderStateException(f"Order {self.order_id} is already cancelled.")
        self.status = OrderStatus.CANCELLED