"""Domain entities module containing the Order aggregate."""

from domain_value_objects import Money


class OrderItem:
    """Represents a single line item belonging to an Order aggregate."""

    def __init__(self, product_id, quantity, unit_price: Money):
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def line_total(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and its lifecycle."""

    def __init__(self, order_id, customer_id, currency="USD"):
        self.order_id = order_id
        self.customer_id = customer_id
        self.currency = currency
        self.items = []
        self.status = "NEW"

    def add_item(self, item: OrderItem):
        self.items.append(item)

    def total(self) -> Money:
        total = Money(0, self.currency)
        for item in self.items:
            total = total.add(item.line_total())
        return total

    def mark_paid(self):
        self.status = "PAID"

    def mark_placed(self):
        self.status = "PLACED"