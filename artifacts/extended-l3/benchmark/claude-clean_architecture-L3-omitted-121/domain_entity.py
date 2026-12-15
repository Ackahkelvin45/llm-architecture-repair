from domain_value_objects import Money, OrderStatus
from domain_exceptions import EmptyOrderError, InvalidOrderStateError


class Customer:
    """Represents a customer who is able to place orders."""

    def __init__(self, customer_id, name, email):
        self.customer_id = customer_id
        self.name = name
        self.email = email


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product_id, quantity, unit_price: Money):
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregates order items and enforces the order's lifecycle rules."""

    def __init__(self, order_id, customer_id):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = []
        self.status = OrderStatus.CREATED

    def add_item(self, item: OrderItem):
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderStateError("Cannot modify a non-draft order")
        self.items.append(item)

    def calculate_total(self) -> Money:
        if not self.items:
            raise EmptyOrderError("Order has no items")
        currency = self.items[0].unit_price.currency
        total = Money(0, currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def mark_paid(self):
        if self.status != OrderStatus.CREATED:
            raise InvalidOrderStateError("Only created orders can be paid")
        if not self.items:
            raise EmptyOrderError("Cannot pay for an empty order")
        self.status = OrderStatus.PAID

    def cancel(self):
        if self.status == OrderStatus.SHIPPED:
            raise InvalidOrderStateError("Cannot cancel a shipped order")
        self.status = OrderStatus.CANCELLED