"""Domain entities representing the order aggregate."""

from domain_value_objects import Money, OrderStatus


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product_id: str, quantity: int, unit_price: Money):
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def line_total(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and its constituent items."""

    def __init__(self, order_id: str, customer_id: str, items):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.CREATED

    def total(self) -> Money:
        if not self.items:
            return Money(0)
        running_total = Money(0, self.items[0].unit_price.currency)
        for item in self.items:
            running_total = running_total.add(item.line_total())
        return running_total

    def mark_paid(self):
        self.status = OrderStatus.PAID

    def mark_failed(self):
        self.status = OrderStatus.FAILED