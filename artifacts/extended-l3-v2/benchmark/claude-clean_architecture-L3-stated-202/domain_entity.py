"""Domain entities describing orders and the business rules they enforce."""

from domain_value_objects import Money, OrderStatus


class InvalidOrderStateError(Exception):
    """Raised when an order transition violates a business invariant."""
    pass


class OrderItem:
    """Represents a single purchasable line item within an order."""

    def __init__(self, sku: str, quantity: int, unit_price: Money):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        self.sku = sku
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root that encapsulates order placement business rules."""

    def __init__(self, order_id: str, customer_id: str):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = []
        self.status = OrderStatus.PENDING

    def add_item(self, item: OrderItem) -> None:
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError("Cannot modify a non-pending order")
        self.items.append(item)

    def total(self) -> Money:
        total = Money(0)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def mark_placed(self) -> None:
        if not self.items:
            raise InvalidOrderStateError("Cannot place an order with no items")
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError("Order already placed")
        self.status = OrderStatus.PLACED

    def mark_paid(self) -> None:
        if self.status != OrderStatus.PLACED:
            raise InvalidOrderStateError("Order must be placed before payment")
        self.status = OrderStatus.PAID