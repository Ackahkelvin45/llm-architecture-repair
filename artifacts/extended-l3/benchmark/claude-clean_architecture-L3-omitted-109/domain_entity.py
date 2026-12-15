import uuid

from domain_value_objects import Money, OrderStatus
from domain_exceptions import (
    InvalidOrderError,
    InvalidOrderStateTransitionError,
    InsufficientStockError,
)


class Product:
    """Domain entity representing a sellable product and its stock level."""

    def __init__(self, product_id, name, price: Money, stock_quantity: int):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock_quantity = stock_quantity

    def reserve_stock(self, quantity):
        if quantity <= 0:
            raise InvalidOrderError("Quantity must be positive")
        if quantity > self.stock_quantity:
            raise InsufficientStockError(
                f"Not enough stock for product {self.name}"
            )
        self.stock_quantity -= quantity


class OrderItem:
    """Domain entity representing a single line item within an order."""

    def __init__(self, product_id, product_name, unit_price: Money, quantity: int):
        if quantity <= 0:
            raise InvalidOrderError("Order item quantity must be positive")
        self.product_id = product_id
        self.product_name = product_name
        self.unit_price = unit_price
        self.quantity = quantity

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Domain entity representing a customer order and its lifecycle."""

    def __init__(self, customer_id, order_id=None):
        self.order_id = order_id or str(uuid.uuid4())
        self.customer_id = customer_id
        self.items = []
        self.status = OrderStatus.PENDING

    def add_item(self, item: OrderItem):
        self.items.append(item)

    def total(self) -> Money:
        if not self.items:
            return Money(0)
        currency = self.items[0].unit_price.currency
        total = Money(0, currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def confirm(self):
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateTransitionError(
                "Only pending orders can be confirmed"
            )
        if not self.items:
            raise InvalidOrderError("Cannot confirm an order without items")
        self.status = OrderStatus.CONFIRMED

    def cancel(self):
        if self.status == OrderStatus.CANCELLED:
            raise InvalidOrderStateTransitionError("Order already cancelled")
        self.status = OrderStatus.CANCELLED