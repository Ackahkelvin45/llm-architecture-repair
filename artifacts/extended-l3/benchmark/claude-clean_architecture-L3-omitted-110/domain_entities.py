from domain_value_objects import Money, OrderStatus
from domain_exceptions import InvalidOrderError


class OrderItem:
    """Represents a single line item belonging to an Order aggregate."""

    def __init__(self, product_id: str, quantity: int, unit_price: Money):
        if quantity <= 0:
            raise InvalidOrderError("Quantity must be a positive integer")
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root that enforces invariants over an order and its items."""

    def __init__(self, order_id: str, customer_id: str, items=None):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items if items is not None else []
        self.status = OrderStatus.PENDING

    def add_item(self, item: OrderItem) -> None:
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderError("Cannot modify an order that is not pending")
        self.items.append(item)

    def total(self) -> Money:
        if not self.items:
            return Money(0.0)
        currency = self.items[0].unit_price.currency
        total = Money(0.0, currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def mark_placed(self) -> None:
        if not self.items:
            raise InvalidOrderError("Cannot place an order that has no items")
        self.status = OrderStatus.PLACED

    def cancel(self) -> None:
        if self.status == OrderStatus.CANCELLED:
            raise InvalidOrderError("Order is already cancelled")
        self.status = OrderStatus.CANCELLED