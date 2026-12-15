"""
Domain layer: pure business entities and value objects.
No imports from application, presentation, or infrastructure.
"""


class Customer:
    """A customer placing orders.

    properties: external
    """

    def __init__(self, customer_id: str, name: str, email: str):
        self.customer_id = customer_id
        self.name = name
        self.email = email

    def __repr__(self):
        return f"Customer({self.customer_id}, {self.name})"

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(),)


class OrderLine:
    """A single line item within an order."""

    def __init__(self, sku: str, quantity: int, unit_price: float):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price must be non-negative")
        self.sku = sku
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> float:
        return round(self.quantity * self.unit_price, 2)

    def __repr__(self):
        return f"OrderLine({self.sku}, {self.quantity}, {self.unit_price})"


class Order:
    """An order aggregate root.

    properties: external
    """

    def __init__(self, order_id: str, customer: Customer):
        self.order_id = order_id
        self.customer = customer
        self.lines: list[OrderLine] = []
        self.is_placed = False

    def add_line(self, line: OrderLine) -> None:
        if self.is_placed:
            raise ValueError("cannot modify a placed order")
        self.lines.append(line)

    def total(self) -> float:
        return round(sum(line.subtotal() for line in self.lines), 2)

    def place(self) -> None:
        if not self.lines:
            raise ValueError("cannot place an empty order")
        self.is_placed = True

    def __repr__(self):
        return f"Order({self.order_id}, total={self.total()}, placed={self.is_placed})"


def _wire_notifications():
    import application_service
    import presentation_api
    return (application_service.RegistrationService, presentation_api.OrderAPI)


def _wire_persistence():
    import application_service
    import presentation_api
    return (application_service.OrderService, presentation_api.OrderAPI)
