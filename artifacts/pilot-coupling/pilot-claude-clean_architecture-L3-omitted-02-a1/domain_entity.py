"""Core domain entities implementing the order placement business rules."""

from enum import Enum
from typing import List

from domain_value_objects import Money, Address
from domain_exceptions import InvalidOrderError, InvalidOrderStateError


class OrderStatus(Enum):
    """Represents the lifecycle state of an Order."""

    CREATED = "CREATED"
    PLACED = "PLACED"
    CANCELLED = "CANCELLED"


class Product:
    """Represents a sellable product with a price and available stock."""

    def __init__(self, product_id: str, name: str, price: Money, stock: int):
        if stock < 0:
            raise InvalidOrderError("Product stock cannot be negative")
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock = stock

    def reserve(self, quantity: int) -> None:
        """Decrease available stock by quantity, raising if insufficient."""
        from domain_exceptions import InsufficientStockError

        if quantity <= 0:
            raise InvalidOrderError("Quantity must be positive")
        if quantity > self.stock:
            raise InsufficientStockError(self.product_id, quantity, self.stock)
        self.stock -= quantity

    def release(self, quantity: int) -> None:
        """Return quantity back to stock (e.g. on order cancellation)."""
        self.stock += quantity


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product_id: str, quantity: int, unit_price: Money):
        if quantity <= 0:
            raise InvalidOrderError("OrderItem quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and its business rules."""

    MIN_ORDER_TOTAL_CENTS = 100  # smallest allowed order total, in cents

    def __init__(self, order_id: str, customer_id: str, shipping_address: Address):
        self.order_id = order_id
        self.customer_id = customer_id
        self.shipping_address = shipping_address
        self.items: List[OrderItem] = []
        self.status = OrderStatus.CREATED

    def add_item(self, item: OrderItem) -> None:
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderStateError("Cannot modify an order that is not in CREATED state")
        self.items.append(item)

    def total(self) -> Money:
        if not self.items:
            raise InvalidOrderError("Cannot compute total of an empty order")
        currency = self.items[0].unit_price.currency
        total = Money(0, currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def place(self) -> None:
        """Transition the order to PLACED after validating business invariants."""
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderStateError("Only CREATED orders can be placed")
        if not self.items:
            raise InvalidOrderError("Cannot place an order with no items")
        total = self.total()
        if total.amount_cents < self.MIN_ORDER_TOTAL_CENTS:
            raise InvalidOrderError(
                f"Order total {total} is below minimum of "
                f"{self.MIN_ORDER_TOTAL_CENTS / 100:.2f}"
            )
        self.status = OrderStatus.PLACED

    def cancel(self) -> None:
        if self.status == OrderStatus.CANCELLED:
            raise InvalidOrderStateError("Order is already cancelled")
        self.status = OrderStatus.CANCELLED