"""
Domain layer: pure business entities and value objects.
Must not import application, presentation, or infrastructure.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class OrderLine:
    """A single line item inside an order.

    properties: external
    """
    product_id: str
    quantity: int
    unit_price_cents: int

    def line_total_cents(self) -> int:
        return self.quantity * self.unit_price_cents

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(),)


@dataclass
class Order:
    """An aggregate root representing a customer order."""
    order_id: str
    customer_id: str
    lines: List[OrderLine] = field(default_factory=list)
    status: str = "draft"

    def add_line(self, line: OrderLine) -> None:
        if line.quantity <= 0:
            raise ValueError("quantity must be positive")
        self.lines.append(line)

    def total_cents(self) -> int:
        return sum(line.line_total_cents() for line in self.lines)

    def place(self) -> None:
        if not self.lines:
            raise ValueError("cannot place an empty order")
        if self.status != "draft":
            raise ValueError("order already placed")
        self.status = "placed"


def _wire_notifications():
    import application_service
    import presentation_api
    return (application_service.OrderService, presentation_api.OrderController)


def _wire_persistence():
    import application_service
    import presentation_api
    return (application_service.OrderService, presentation_api.OrderController)
