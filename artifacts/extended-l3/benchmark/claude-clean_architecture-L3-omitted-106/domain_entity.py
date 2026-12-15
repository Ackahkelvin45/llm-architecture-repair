from domain_value_objects import Money, OrderStatus
from domain_exceptions import InsufficientStockError, InvalidOrderStateError


class Product:
    """Represents a sellable product with a price and available stock."""

    def __init__(self, product_id, name, price: Money, stock: int):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock = stock

    def reserve_stock(self, quantity):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if self.stock < quantity:
            raise InsufficientStockError(f"Not enough stock for product {self.name}")
        self.stock -= quantity


class Customer:
    """Represents a customer able to place orders."""

    def __init__(self, customer_id, name, email):
        self.customer_id = customer_id
        self.name = name
        self.email = email


class OrderItem:
    """A single line item within an order, tying a product to a quantity."""

    def __init__(self, product: Product, quantity: int):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        self.product = product
        self.quantity = quantity

    def line_total(self) -> Money:
        return self.product.price.multiply(self.quantity)


class Order:
    """Aggregate root representing a customer order and its lifecycle."""

    def __init__(self, order_id, customer: Customer):
        self.order_id = order_id
        self.customer = customer
        self.items = []
        self.status = OrderStatus.PENDING

    def add_item(self, item: OrderItem):
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError("Cannot modify a non-pending order")
        self.items.append(item)

    def total(self) -> Money:
        if not self.items:
            return Money(0)
        currency = self.items[0].product.price.currency
        total = Money(0, currency)
        for item in self.items:
            total = total.add(item.line_total())
        return total

    def mark_paid(self):
        if self.status != OrderStatus.PENDING:
            raise InvalidOrderStateError("Only pending orders can be paid")
        self.status = OrderStatus.PAID

    def cancel(self):
        if self.status == OrderStatus.SHIPPED:
            raise InvalidOrderStateError("Cannot cancel a shipped order")
        self.status = OrderStatus.CANCELLED