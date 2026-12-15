"""Core domain entities and aggregates for the order placement feature."""

from domain_value_objects import Money, OrderStatus
from domain_exceptions import InvalidOrderError, InsufficientStockError


class Product:
    """Represents a sellable product with pricing and available stock."""

    def __init__(self, product_id, name, unit_price: Money, stock: int):
        self.product_id = product_id
        self.name = name
        self.unit_price = unit_price
        self.stock = stock

    def reserve(self, quantity):
        """Decrements available stock, raising an error when insufficient."""
        if quantity <= 0:
            raise InvalidOrderError("Quantity must be positive")
        if quantity > self.stock:
            raise InsufficientStockError(
                f"Not enough stock for product {self.product_id}"
            )
        self.stock -= quantity


class Customer:
    """Represents a customer who can place orders."""

    def __init__(self, customer_id, name, email):
        self.customer_id = customer_id
        self.name = name
        self.email = email


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product_id, quantity, unit_price: Money):
        if quantity <= 0:
            raise InvalidOrderError("Order item quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        """Calculates the subtotal for this line item."""
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and its line items."""

    def __init__(self, order_id, customer_id, currency="USD"):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = []
        self.status = OrderStatus.PENDING
        self.currency = currency

    def add_item(self, item: OrderItem):
        """Adds a line item to the order, enforcing invariants."""
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderError("Cannot modify an order that is not pending")
        if item.unit_price.currency != self.currency:
            raise InvalidOrderError("Item currency mismatch with order currency")
        self.items.append(item)

    def total(self) -> Money:
        """Computes the total monetary value of the order."""
        total = Money(0, self.currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def place(self):
        """Transitions the order to the PLACED state."""
        if not self.items:
            raise InvalidOrderError("Cannot place an order without items")
        self.status = OrderStatus.PLACED

    def cancel(self):
        """Transitions the order to the CANCELLED state."""
        if self.status == OrderStatus.CANCELLED:
            raise InvalidOrderError("Order is already cancelled")
        self.status = OrderStatus.CANCELLED