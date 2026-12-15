"""Application layer: orchestration of use cases on top of the domain model."""

from dataclasses import dataclass
from typing import Protocol, List

from domain_entity import Order, OrderLine, Money, DomainError, DomainPolicy


class OrderRepository(Protocol):
    """Port describing persistence operations required by the OrderService."""

    def save(self, order: Order) -> None:
        """Persist the given order."""
        ...

    def get(self, order_id: str) -> Order:
        """Retrieve an order by identifier."""
        ...


@dataclass
class PlaceOrderResult:
    """Data transfer object describing the outcome of placing an order."""

    order_id: str
    total_cents: int
    currency: str
    line_count: int


class OrderService:
    """Application service coordinating the 'place order' use case."""

    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    def create_order(self, order_id: str, customer_id: str) -> Order:
        """Create a new, empty order for a customer and persist it."""
        order = Order(order_id=order_id, customer_id=customer_id)
        self._repository.save(order)
        return order

    def add_item(self, order_id: str, sku: str, quantity: int,
                 unit_price_cents: int, currency: str = "USD") -> None:
        """Add a line item to an existing order, then persist it."""
        order = self._repository.get(order_id)
        line = OrderLine(sku=sku, quantity=quantity,
                         unit_price=Money(unit_price_cents, currency))
        order.add_line(line)
        self._repository.save(order)

    def place_order(self, order_id: str) -> PlaceOrderResult:
        """Validate and place an order, returning a summary of the result."""
        order = self._repository.get(order_id)
        DomainPolicy.validate_order_meets_minimum(order)
        order.place()
        self._repository.save(order)
        total = order.total()
        return PlaceOrderResult(
            order_id=order.order_id,
            total_cents=total.amount_cents,
            currency=total.currency,
            line_count=len(order.lines),
        )