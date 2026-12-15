from domain_value_objects import Money, OrderStatus
from domain_exceptions import EmptyOrderError, InvalidOrderError


class Customer:
    """Represents a customer who is able to place orders."""

    def __init__(self, customer_id, name, email):
        self.customer_id = customer_id
        self.name = name
        self.email = email


class OrderItem:
    """Represents a single line item that belongs to an order."""

    def __init__(self, product_id, quantity, unit_price: Money):
        if quantity <= 0:
            raise InvalidOrderError("Quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def line_total(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and enforcing its invariants."""

    def __init__(self, order_id, customer_id):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = []
        self.status = OrderStatus.PENDING

    def add_item(self, item: OrderItem):
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderError("Cannot modify an order that is not pending")
        self.items.append(item)

    def total(self) -> Money:
        if not self.items:
            return Money(0)
        currency = self.items[0].unit_price.currency
        running_total = Money(0, currency)
        for item in self.items:
            running_total = running_total.add(item.line_total())
        return running_total

    def place(self):
        if not self.items:
            raise EmptyOrderError("Cannot place an order with no items")
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderError("Order has already been processed")
        self.status = OrderStatus.PLACED

    def cancel(self):
        if self.status == OrderStatus.CANCELLED:
            raise InvalidOrderError("Order is already cancelled")
        self.status = OrderStatus.CANCELLED