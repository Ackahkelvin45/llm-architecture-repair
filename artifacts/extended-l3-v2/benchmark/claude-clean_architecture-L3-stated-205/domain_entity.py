from domain_value_objects import Money, OrderStatus


class OrderItem:
    """Entity representing a single purchasable line item within an order."""

    def __init__(self, product_id, quantity, unit_price: Money):
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def line_total(self) -> Money:
        return Money(self.unit_price.amount * self.quantity, self.unit_price.currency)


class Order:
    """Aggregate root entity encapsulating order invariants and lifecycle."""

    def __init__(self, order_id, customer_id, items):
        if not items:
            raise ValueError("Order must contain at least one item")
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.PENDING

    def total_amount(self) -> Money:
        total = self.items[0].line_total()
        for item in self.items[1:]:
            total = total.add(item.line_total())
        return total

    def confirm(self):
        self.status = OrderStatus.CONFIRMED

    def reject(self):
        self.status = OrderStatus.REJECTED