from typing import List

from domain_value_objects import Money, OrderStatus
from domain_exceptions import EmptyOrderError, InvalidQuantityError


class Product:
    """Represents a sellable product with an identifier, name and unit price."""

    def __init__(self, product_id: str, name: str, unit_price: Money):
        self.product_id = product_id
        self.name = name
        self.unit_price = unit_price


class Customer:
    """Represents a customer capable of placing orders."""

    def __init__(self, customer_id: str, name: str, email: str):
        self.customer_id = customer_id
        self.name = name
        self.email = email


class OrderItem:
    """Represents a single line item within an order: a product and its quantity."""

    def __init__(self, product: Product, quantity: int):
        if quantity <= 0:
            raise InvalidQuantityError(f"Quantity must be positive, got {quantity}")
        self.product = product
        self.quantity = quantity

    def subtotal(self) -> Money:
        return self.product.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer's order, its items and status."""

    def __init__(self, order_id: str, customer: Customer):
        self.order_id = order_id
        self.customer = customer
        self.items: List[OrderItem] = []
        self.status = OrderStatus.PENDING

    def add_item(self, item: OrderItem) -> None:
        self.items.append(item)

    def total(self) -> Money:
        if not self.items:
            raise EmptyOrderError("Cannot compute total of an empty order")
        currency = self.items[0].product.unit_price.currency
        running_total = Money(0.0, currency)
        for item in self.items:
            running_total = running_total.add(item.subtotal())
        return running_total

    def mark_paid(self) -> None:
        if self.status != OrderStatus.PENDING:
            raise ValueError("Only pending orders can be marked as paid")
        self.status = OrderStatus.PAID

    def cancel(self) -> None:
        self.status = OrderStatus.CANCELLED