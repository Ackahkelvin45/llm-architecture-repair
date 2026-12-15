"""Domain entities for the order placement feature (Hexagonal core)."""

import itertools

_id_counter = itertools.count(1)


class Product:
    """Represents a sellable product with stock tracking."""

    def __init__(self, product_id: str, name: str, price: float, stock: int):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock = stock

    def has_enough_stock(self, quantity: int) -> bool:
        """Return True if there is enough stock to fulfil the quantity."""
        return self.stock >= quantity

    def reduce_stock(self, quantity: int) -> None:
        """Reduce stock by quantity, assuming availability was checked."""
        self.stock -= quantity


class Customer:
    """Represents a customer placing an order."""

    def __init__(self, customer_id: str, name: str, email: str):
        self.customer_id = customer_id
        self.name = name
        self.email = email


class OrderItem:
    """A single line item within an order."""

    def __init__(self, product_id: str, quantity: int, unit_price: float):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def line_total(self) -> float:
        """Compute the total cost for this line item."""
        return self.quantity * self.unit_price


class Order:
    """Aggregate root representing a customer order and its lifecycle."""

    STATUS_PENDING = "PENDING"
    STATUS_PAID = "PAID"
    STATUS_CANCELLED = "CANCELLED"

    def __init__(self, customer_id: str, items):
        self.order_id = str(next(_id_counter))
        self.customer_id = customer_id
        self.items = items
        self.status = Order.STATUS_PENDING

    def calculate_total(self) -> float:
        """Sum up all line item totals for this order."""
        return sum(item.line_total() for item in self.items)

    def mark_paid(self) -> None:
        """Transition the order to PAID status."""
        if self.status != Order.STATUS_PENDING:
            raise ValueError("Only pending orders can be marked paid")
        self.status = Order.STATUS_PAID

    def cancel(self) -> None:
        """Transition the order to CANCELLED status."""
        if self.status == Order.STATUS_PAID:
            raise ValueError("Cannot cancel a paid order")
        self.status = Order.STATUS_CANCELLED