"""Core domain entities and the Order aggregate root."""
import uuid

from domain_value_objects import Money
from domain_exceptions import InsufficientStockError, InvalidOrderError


class OrderStatus:
    """Enumerates the valid lifecycle states of an Order."""

    CREATED = "CREATED"
    PAID = "PAID"
    SHIPPED = "SHIPPED"
    CANCELLED = "CANCELLED"


class Product:
    """Represents a sellable product and encapsulates stock management rules."""

    def __init__(self, product_id, name, price: Money, stock_quantity: int):
        self.id = product_id
        self.name = name
        self.price = price
        self.stock_quantity = stock_quantity

    def decrease_stock(self, quantity):
        """Reduces available stock, enforcing business invariants."""
        if quantity <= 0:
            raise InvalidOrderError("Quantity must be positive")
        if quantity > self.stock_quantity:
            raise InsufficientStockError(f"Not enough stock for product {self.name}")
        self.stock_quantity -= quantity


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product_id, product_name, unit_price: Money, quantity: int):
        if quantity <= 0:
            raise InvalidOrderError("OrderItem quantity must be positive")
        self.product_id = product_id
        self.product_name = product_name
        self.unit_price = unit_price
        self.quantity = quantity

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and its lifecycle rules."""

    def __init__(self, customer_id, shipping_address, order_id=None):
        self.id = order_id or str(uuid.uuid4())
        self.customer_id = customer_id
        self.shipping_address = shipping_address
        self.items = []
        self.status = OrderStatus.CREATED

    def add_item(self, item: OrderItem):
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderError("Cannot add items to a non-created order")
        self.items.append(item)

    def calculate_total(self) -> Money:
        if not self.items:
            raise InvalidOrderError("Cannot calculate total of an empty order")
        currency = self.items[0].unit_price.currency
        total = Money(0, currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def mark_paid(self):
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderError("Only created orders can be marked paid")
        self.status = OrderStatus.PAID

    def cancel(self):
        if self.status == OrderStatus.SHIPPED:
            raise InvalidOrderError("Cannot cancel a shipped order")
        self.status = OrderStatus.CANCELLED