from domain_value_objects import Money, OrderStatus
from domain_exceptions import InvalidOrderStateError, InsufficientStockError


class Product:
    """Represents a sellable product with a price and available stock."""

    def __init__(self, product_id, name, unit_price: Money, stock: int):
        self.product_id = product_id
        self.name = name
        self.unit_price = unit_price
        self.stock = stock

    def reserve(self, quantity: int):
        if quantity > self.stock:
            raise InsufficientStockError(
                f"Not enough stock for {self.name}: requested {quantity}, "
                f"available {self.stock}"
            )
        self.stock -= quantity

    def release(self, quantity: int):
        self.stock += quantity


class OrderItem:
    """Represents a single line item within an order."""

    def __init__(self, product_id, product_name, unit_price: Money, quantity: int):
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        self.product_id = product_id
        self.product_name = product_name
        self.unit_price = unit_price
        self.quantity = quantity

    def line_total(self) -> Money:
        return self.unit_price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and its lifecycle."""

    def __init__(self, order_id, customer_id, items):
        if not items:
            raise ValueError("Order must contain at least one item")
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items
        self.status = OrderStatus.PENDING

    def total(self) -> Money:
        currency = self.items[0].unit_price.currency
        total = Money(0, currency)
        for item in self.items:
            total = total.add(item.line_total())
        return total

    def confirm(self):
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError("Only pending orders can be confirmed")
        self.status = OrderStatus.CONFIRMED

    def cancel(self):
        if self.status == OrderStatus.CANCELLED:
            raise InvalidOrderStateError("Order already cancelled")
        self.status = OrderStatus.CANCELLED