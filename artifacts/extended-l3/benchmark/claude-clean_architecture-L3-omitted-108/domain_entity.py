"""Core domain entities: Product and Order."""
from domain_value_objects import Money, OrderStatus
from domain_exceptions import OutOfStockError, InvalidOrderStateError, InvalidOrderDataError


class Product:
    """Represents a sellable product with a mutable stock level."""

    def __init__(self, product_id, name, unit_price, stock_quantity):
        self.product_id = product_id
        self.name = name
        self.unit_price = unit_price  # Money
        self.stock_quantity = stock_quantity

    def reserve(self, quantity):
        """Decrease stock to reserve units for an order. Raises OutOfStockError if insufficient."""
        if quantity <= 0:
            raise InvalidOrderDataError("Quantity must be positive")
        if quantity > self.stock_quantity:
            raise OutOfStockError(
                f"Not enough stock for product {self.product_id}: "
                f"requested {quantity}, available {self.stock_quantity}"
            )
        self.stock_quantity -= quantity

    def release(self, quantity):
        """Return previously reserved units back to stock (used on cancellation)."""
        self.stock_quantity += quantity


class OrderItem:
    """A single line item inside an Order, capturing quantity and price at purchase time."""

    def __init__(self, product_id, quantity, unit_price):
        if quantity <= 0:
            raise InvalidOrderDataError("Order item quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price  # Money

    def line_total(self):
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and its items."""

    def __init__(self, order_id, customer_id, items):
        if not items:
            raise InvalidOrderDataError("An order must contain at least one item")
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.PENDING

    def total(self):
        total = Money(0)
        for item in self.items:
            total = total.add(item.line_total())
        return total

    def mark_paid(self):
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError(f"Cannot pay order in status {self.status}")
        self.status = OrderStatus.PAID

    def cancel(self):
        if self.status == OrderStatus.CANCELLED:
            raise InvalidOrderStateError("Order is already cancelled")
        if self.status == OrderStatus.PAID:
            raise InvalidOrderStateError("Cannot cancel a paid order")
        self.status = OrderStatus.CANCELLED