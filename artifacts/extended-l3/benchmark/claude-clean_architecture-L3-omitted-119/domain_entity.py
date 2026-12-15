from domain_value_objects import Money, Address
from domain_exceptions import InvalidOrderError


class OrderStatus:
    """Enumeration-like holder for the valid states of an Order."""
    CREATED = "CREATED"
    CONFIRMED = "CONFIRMED"
    PAID = "PAID"
    CANCELLED = "CANCELLED"


class OrderItem:
    """Represents a single line item belonging to an order."""

    def __init__(self, product_id, name, unit_price: Money, quantity: int):
        if quantity <= 0:
            raise InvalidOrderError("Quantity must be positive")
        self.product_id = product_id
        self.name = name
        self.unit_price = unit_price
        self.quantity = quantity

    def line_total(self) -> Money:
        return self.unit_price.multiply(self.quantity)

    def __repr__(self):
        return f"OrderItem({self.name} x{self.quantity})"


class Order:
    """Aggregate root encapsulating order data and business invariants."""

    def __init__(self, order_id, customer_id, shipping_address: Address):
        self.order_id = order_id
        self.customer_id = customer_id
        self.shipping_address = shipping_address
        self.items = []
        self.status = OrderStatus.CREATED

    def add_item(self, item: OrderItem):
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderError("Cannot add items to a non-draft order")
        self.items.append(item)

    def total(self) -> Money:
        if not self.items:
            raise InvalidOrderError("Order has no items")
        currency = self.items[0].unit_price.currency
        total = Money(0, currency)
        for item in self.items:
            total = total.add(item.line_total())
        return total

    def confirm(self):
        if not self.items:
            raise InvalidOrderError("Cannot confirm an empty order")
        self.status = OrderStatus.CONFIRMED

    def mark_paid(self):
        if self.status != OrderStatus.CONFIRMED:
            raise InvalidOrderError("Order must be confirmed before it can be paid")
        self.status = OrderStatus.PAID

    def cancel(self):
        if self.status == OrderStatus.PAID:
            raise InvalidOrderError("Cannot cancel an order that has already been paid")
        self.status = OrderStatus.CANCELLED

    def __repr__(self):
        return f"Order({self.order_id}, status={self.status}, items={len(self.items)})"