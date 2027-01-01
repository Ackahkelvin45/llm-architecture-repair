"""Domain layer: pure business entities and domain rules, no outside imports."""


class Customer:
    """A customer who can place orders; owns their identity and contact email."""

    def __init__(self, customer_id: str, name: str, email: str):
        if not customer_id:
            raise ValueError("customer_id is required")
        if "@" not in email:
            raise ValueError("invalid email address")
        self.customer_id = customer_id
        self.name = name
        self.email = email


class OrderLine:
    """A single line of an order: a product, its unit price and quantity."""

    def __init__(self, product_id: str, unit_price: int, quantity: int):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price must not be negative")
        self.product_id = product_id
        self.unit_price = unit_price
        self.quantity = quantity

    @property
    def subtotal(self) -> int:
        """Return the line total (unit price times quantity)."""
        return self.unit_price * self.quantity


class Order:
    """An order aggregate: collects lines and enforces domain invariants."""

    def __init__(self, order_id: str, customer: Customer):
        self.order_id = order_id
        self.customer = customer
        self.lines: list[OrderLine] = []
        self.status = "OPEN"

    def add_line(self, line: OrderLine) -> None:
        """Append a validated order line."""
        self.lines.append(line)

    def total(self) -> int:
        """Compute the order total across all lines."""
        return sum(line.subtotal for line in self.lines)

    def confirm(self) -> None:
        """Move the order to CONFIRMED, rejecting empty orders."""
        if not self.lines:
            raise ValueError("cannot confirm an empty order")
        if self.status == "CONFIRMED":
            raise ValueError("order already confirmed")
        self.status = "CONFIRMED"


class DomainError(Exception):
    """Raised when a domain invariant is violated."""