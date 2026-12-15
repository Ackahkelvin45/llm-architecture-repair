"""Core domain entities encapsulating business rules and invariants."""
from typing import List

from domain_value_objects import Money, OrderStatus
from domain_exceptions import InvalidOrderStateError, InsufficientStockError


class Product:
    """Represents a sellable product with pricing and stock information."""

    def __init__(self, product_id: str, name: str, price: Money, stock: int):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock = stock

    def reserve(self, quantity: int) -> None:
        """Deduct quantity from stock, raising if insufficient stock exists."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if quantity > self.stock:
            raise InsufficientStockError(self.product_id, quantity, self.stock)
        self.stock -= quantity

    def release(self, quantity: int) -> None:
        """Return quantity back to stock, e.g. after order cancellation."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        self.stock += quantity


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product_id: str, quantity: int, unit_price: Money):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        """Compute the subtotal for this line item."""
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and its lifecycle."""

    def __init__(self, order_id: str, customer_id: str):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items: List[OrderItem] = []
        self.status = OrderStatus.CREATED

    def add_item(self, item: OrderItem) -> None:
        """Add a line item, only permitted while the order is CREATED."""
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderStateError(self.order_id, self.status.value, "add item to")
        self.items.append(item)

    def total(self) -> Money:
        """Sum all line item subtotals into the order total."""
        if not self.items:
            return Money(0)
        currency = self.items[0].unit_price.currency
        result = Money(0, currency)
        for item in self.items:
            result = result.add(item.subtotal())
        return result

    def mark_paid(self) -> None:
        """Transition the order to PAID."""
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderStateError(self.order_id, self.status.value, "pay")
        self.status = OrderStatus.PAID

    def cancel(self) -> None:
        """Transition the order to CANCELLED, releasing any reservations."""
        if self.status not in (OrderStatus.CREATED, OrderStatus.PAID):
            raise InvalidOrderStateError(self.order_id, self.status.value, "cancel")
        self.status = OrderStatus.CANCELLED