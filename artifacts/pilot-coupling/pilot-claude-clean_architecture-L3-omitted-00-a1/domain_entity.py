"""Domain entities that carry identity and core business behaviour."""

from decimal import Decimal
from typing import List

from domain_value_objects import Money, OrderStatus
from domain_exceptions import EmptyOrderError, InvalidOrderStateError


class OrderItem:
    """A single line item belonging to an Order."""

    def __init__(self, product_id: str, name: str, unit_price: Money, quantity: int):
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        self.product_id = product_id
        self.name = name
        self.unit_price = unit_price
        self.quantity = quantity

    def subtotal(self) -> Money:
        """Compute the line item subtotal."""
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and its behaviour."""

    def __init__(self, order_id: str, customer_id: str):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items: List[OrderItem] = []
        self.status = OrderStatus.PENDING

    def add_item(self, item: OrderItem) -> None:
        """Add a line item to the order."""
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError("Cannot modify an order that is not pending")
        self.items.append(item)

    def ensure_not_empty(self) -> None:
        """Guard clause verifying the order contains at least one item."""
        if not self.items:
            raise EmptyOrderError(f"Order {self.order_id} has no items")

    def total(self) -> Money:
        """Compute the total price of the order."""
        self.ensure_not_empty()
        currency = self.items[0].unit_price.currency
        total = Money(Decimal(0), currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def mark_as_paid(self) -> None:
        """Transition the order to the PAID state."""
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError("Only a pending order can be paid")
        self.status = OrderStatus.PAID

    def cancel(self) -> None:
        """Transition the order to the CANCELLED state."""
        if self.status == OrderStatus.SHIPPED:
            raise InvalidOrderStateError("Cannot cancel an order that has shipped")
        self.status = OrderStatus.CANCELLED