from domain_value_objects import Money, OrderStatus
from domain_exceptions import EmptyOrderError, InvalidOrderStateError


class Customer:
    """Represents a customer entity within the domain."""

    def __init__(self, customer_id: str, name: str, email: str):
        self.customer_id = customer_id
        self.name = name
        self.email = email


class OrderItem:
    """Represents a single line item within an order, encapsulating pricing rules."""

    def __init__(self, product_id: str, name: str, unit_price: Money, quantity: int):
        if quantity <= 0:
            raise ValueError("Quantity must be a positive integer")
        self.product_id = product_id
        self.name = name
        self.unit_price = unit_price
        self.quantity = quantity

    def subtotal(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and enforcing its lifecycle invariants."""

    def __init__(self, order_id: str, customer_id: str, currency: str = "USD"):
        self.order_id = order_id
        self.customer_id = customer_id
        self.currency = currency
        self.items = []
        self.status = OrderStatus.PENDING

    def add_item(self, item: OrderItem) -> None:
        if item.unit_price.currency != self.currency:
            raise ValueError("Item currency does not match order currency")
        self.items.append(item)

    def total(self) -> Money:
        if not self.items:
            raise EmptyOrderError("Cannot compute total of an empty order")
        total = Money(0, self.currency)
        for item in self.items:
            total = total.add(item.subtotal())
        return total

    def mark_paid(self) -> None:
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError(f"Cannot pay order in state {self.status}")
        if not self.items:
            raise EmptyOrderError("Cannot pay for an empty order")
        self.status = OrderStatus.PAID

    def cancel(self) -> None:
        if self.status == OrderStatus.PAID:
            raise InvalidOrderStateError("Cannot cancel an order that has already been paid")
        self.status = OrderStatus.CANCELLED